import math

from ortools.sat.python import cp_model

from app.redistribution.config import (
    SOLVER_MAX_TIME_SECONDS,
    SOLVER_WORKERS,
    SOLVER_RANDOM_SEED,
    DEFAULT_DONOR_BUFFER_DAYS,
    OPTIMIZATION_WEIGHTS,
)

from app.redistribution.eligibility import (
    get_eligible_batches,
    calculate_donor_transferable_quantity,
)

from app.redistribution.shortage import (
    calculate_recipient_shortage,
)

from app.redistribution.prioritization import (
    calculate_recipient_priority,
)


def optimize_redistribution(request):

    model = cp_model.CpModel()

    donors = {
        (d.facility_id, d.medicine_id): d
        for d in request.donors
    }

    recipients = {
        (r.facility_id, r.medicine_id): r
        for r in request.recipients
    }

    routes = {
        (
            route.donor_facility_id,
            route.recipient_facility_id,
        ): route
        for route in request.routes
    }

    # Candidate allocation records.
    candidates = []

    # Variables and objective coefficients.
    allocation_vars = {}
    activation_vars = {}

    # Recipient shortages.
    recipient_shortages = {
        key: calculate_recipient_shortage(recipient)
        for key, recipient in recipients.items()
    }

    # Donor capacities, calculated per medicine.
    donor_capacities = {}

    for donor_key, donor in donors.items():

        eligible_by_route = {}

        # Build route-specific eligible batches because transit time
        # affects remaining shelf life.
        for recipient_key, recipient in recipients.items():

            if donor.medicine_id != recipient.medicine_id:
                continue

            route_key = (
                donor.facility_id,
                recipient.facility_id,
            )

            route = routes.get(route_key)

            if route is None or not route.route_available:
                continue

            eligible = get_eligible_batches(
                donor,
                route,
                request.minimum_remaining_shelf_life_days,
            )

            eligible_by_route[recipient.facility_id] = eligible

        # Use the most conservative eligible-stock view for the
        # donor's total transferable limit. Batch-level limits below
        # will still apply to every actual route.
        all_eligible_batches = {}

        for eligible in eligible_by_route.values():
            for batch in eligible:
                batch_id = batch["batch_id"]

                existing = all_eligible_batches.get(batch_id)

                if existing is None:
                    all_eligible_batches[batch_id] = batch
                else:
                    existing["available_quantity"] = min(
                        existing["available_quantity"],
                        batch["available_quantity"],
                    )

        donor_capacities[donor_key] = (
            calculate_donor_transferable_quantity(
                donor,
                list(all_eligible_batches.values()),
                DEFAULT_DONOR_BUFFER_DAYS,
            )
        )

        for recipient_key, recipient in recipients.items():

            if donor.medicine_id != recipient.medicine_id:
                continue

            if recipient_shortages[recipient_key] <= 0:
                continue

            route_key = (
                donor.facility_id,
                recipient.facility_id,
            )

            route = routes.get(route_key)

            if route is None or not route.route_available:
                continue

            eligible_batches = eligible_by_route.get(
                recipient.facility_id,
                [],
            )

            for batch in eligible_batches:

                maximum_batch_quantity = (
                    batch["available_quantity"]
                )

                if maximum_batch_quantity <= 0:
                    continue

                # Integer decision variable: number of units.
                key = (
                    donor.facility_id,
                    recipient.facility_id,
                    donor.medicine_id,
                    batch["batch_id"],
                )

                upper_bound = min(
                    maximum_batch_quantity,
                    recipient_shortages[recipient_key],
                    donor_capacities[donor_key],
                )

                if upper_bound <= 0:
                    continue

                variable = model.NewIntVar(
                    0,
                    upper_bound,
                    f"x_{len(candidates)}",
                )

                active = model.NewBoolVar(
                    f"active_{len(candidates)}"
                )

                model.Add(variable <= upper_bound * active)
                model.Add(variable >= active)

                allocation_vars[key] = variable
                activation_vars[key] = active

                priority = calculate_recipient_priority(
                    recipient
                )

                # Integer objective coefficients.
                urgency_weight = (
                    OPTIMIZATION_WEIGHTS["recipient_urgency"]
                )

                criticality_weight = (
                    OPTIMIZATION_WEIGHTS["clinical_criticality"]
                )

                stockout_weight = (
                    OPTIMIZATION_WEIGHTS["stockout_risk"]
                )

                quantity_weight = (
                    OPTIMIZATION_WEIGHTS["quantity_fulfilled"]
                )

                distance_penalty = (
                    OPTIMIZATION_WEIGHTS["distance_penalty"]
                )

                recipient_value = (
                    priority * urgency_weight
                    + recipient.criticality_score * criticality_weight
                    + recipient.stockout_probability_7d
                    * 100
                    * stockout_weight
                    + quantity_weight
                )

                # Penalize longer routes.
                route_penalty = (
                    route.distance_km * distance_penalty
                )

                # Penalize expensive transport.
                cost_penalty = (
                    route.transport_cost
                    * 0.01
                )

                # Prefer batches closer to expiry, but only when
                # the remaining shelf-life condition is satisfied.
                expiry_bonus = max(
                    0,
                    180 - batch["expiry_days"],
                ) * OPTIMIZATION_WEIGHTS["expiry_preference"]

                coefficient = max(
                    1,
                    int(
                        recipient_value
                        + expiry_bonus
                        - route_penalty
                        - cost_penalty
                    ),
                )

                candidates.append({
                    "key": key,
                    "variable": variable,
                    "active": active,
                    "upper_bound": upper_bound,
                    "coefficient": coefficient,
                    "donor_key": donor_key,
                    "recipient_key": recipient_key,
                    "route_key": route_key,
                    "batch": batch,
                })

    # ---------------------------------------------------------
    # Constraint 1: Total allocation from each donor cannot
    # exceed transferable stock.
    # ---------------------------------------------------------
    for donor_key, capacity in donor_capacities.items():

        donor_variables = [
            variable
            for key, variable in allocation_vars.items()
            if key[0] == donor_key[0]
            and key[2] == donor_key[1]
        ]

        if donor_variables:
            model.Add(
                sum(donor_variables) <= capacity
            )

    # ---------------------------------------------------------
    # Constraint 2: Recipient allocation cannot exceed shortage.
    # ---------------------------------------------------------
    for recipient_key, shortage in recipient_shortages.items():

        recipient_variables = [
            variable
            for key, variable in allocation_vars.items()
            if key[1] == recipient_key[0]
            and key[2] == recipient_key[1]
        ]

        if recipient_variables:
            model.Add(
                sum(recipient_variables) <= shortage
            )

    # ---------------------------------------------------------
    # Constraint 3: Route vehicle capacity.
    #
    # A capacity of zero means no route capacity was supplied.
    # The route is then treated as not having an optimization
    # capacity limit. Production integrations should supply it.
    # ---------------------------------------------------------
    for route_key, route in routes.items():

        if route.vehicle_capacity <= 0:
            continue

        route_variables = [
            variable
            for key, variable in allocation_vars.items()
            if key[0] == route.donor_facility_id
            and key[1] == route.recipient_facility_id
        ]

        if route_variables:
            model.Add(
                sum(route_variables)
                <= route.vehicle_capacity
            )

    # ---------------------------------------------------------
    # Constraint 4: Limit number of proposed transfers.
    # ---------------------------------------------------------
    if request.maximum_recommendations is not None:
        model.Add(
            sum(activation_vars.values())
            <= request.maximum_recommendations
        )

    # ---------------------------------------------------------
    # Objective: maximize risk-adjusted allocation value.
    # ---------------------------------------------------------
    objective_terms = []

    for candidate in candidates:
        objective_terms.append(
            candidate["coefficient"]
            * candidate["variable"]
        )

    if objective_terms:
        model.Maximize(sum(objective_terms))

    solver = cp_model.CpSolver()

    solver.parameters.max_time_in_seconds = (
        SOLVER_MAX_TIME_SECONDS
    )

    solver.parameters.num_search_workers = (
        SOLVER_WORKERS
    )

    solver.parameters.random_seed = (
        SOLVER_RANDOM_SEED
    )

    status = solver.Solve(model)

    status_name = solver.StatusName(status)

    if status not in (
        cp_model.OPTIMAL,
        cp_model.FEASIBLE,
    ):
        return {
            "solver_status": status_name,
            "allocations": [],
            "objective_value": None,
        }

    allocations = []

    for candidate in candidates:

        quantity = solver.Value(
            candidate["variable"]
        )

        if quantity <= 0:
            continue

        allocations.append({
            "donor_facility_id": candidate["key"][0],
            "recipient_facility_id": candidate["key"][1],
            "medicine_id": candidate["key"][2],
            "batch_id": candidate["key"][3],
            "quantity": quantity,
            "route_key": candidate["route_key"],
            "batch": candidate["batch"],
        })

    return {
        "solver_status": status_name,
        "allocations": allocations,
        "objective_value": solver.ObjectiveValue(),
    }