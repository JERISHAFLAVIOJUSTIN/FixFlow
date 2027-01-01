
def generate_project_brief(project_request, analysis, client_answers=None):

    if client_answers is None:
        client_answers = {}

    confirmed = analysis.get("confirmed_requirements", [])
    missing = analysis.get("missing_details", [])
    unclear = analysis.get("unclear_points", [])

    brief = {
        "project_title": "Project Brief",

        "project_overview": project_request,

        "project_objective": [],

        "target_users": [],

        "confirmed_features": [],

        "platform": [],

        "constraints": [],

        "client_clarifications": [],

        "missing_details": missing,

        "unclear_points": unclear,

        "assumptions": [
            "No additional assumptions have been confirmed."
        ],

        "acceptance_criteria": [
            "All confirmed requirements should be implemented.",
            "The application should meet the client's stated requirements.",
            "Client clarifications should be considered during development.",
            "Missing and unclear requirements should be clarified.",
            "The final application should be tested before delivery."
        ]
    }

    # Organize confirmed requirements
    for item in confirmed:

        category = item.get("category")
        details = item.get("details", [])

        if category == "Project goal":
            brief["project_objective"].extend(details)

        elif category == "Target users":
            brief["target_users"].extend(details)

        elif category == "Features":
            brief["confirmed_features"].extend(details)

        elif category == "Platform":
            brief["platform"].extend(details)

        elif category == "Constraints":
            brief["constraints"].extend(details)

    # Remove duplicate entries while preserving order
    for key in [
        "project_objective",
        "target_users",
        "confirmed_features",
        "platform",
        "constraints"
    ]:
        brief[key] = list(dict.fromkeys(brief[key]))

    # Store client answers separately
    for question, answer in client_answers.items():

        brief["client_clarifications"].append({
            "question": question,
            "answer": answer
        })

    return brief
