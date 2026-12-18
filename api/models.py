from typing import Any
from pydantic import BaseModel, ConfigDict, Field


class EvaluateRequest(BaseModel):
    policy: str = Field(
        description=(
            "An ODRL policy serialized as a string. "
            "All major RDF serialisations like Turtle (TTL) and JSON-LD are supported. "
        )
    )

    sotw: str = Field(
        description=(
            "A State of the World object (log of events) in CSV format serialised as a string. "
            "It should include, at a minimum, a one column for each feature of the policy, reusing the same IRIs. "
            "Use function /get_policy_features to see the list of required features and their IRIs. "
        )
    )

    evaluation_state: dict | None = Field(
        default=None,
        description=(
            "Optional Evaluation State returned by a previous call to "
            "/evaluate_policy_on_sotw. If provided, evaluation resumes from "
            "this state instead of starting a new evaluation. Use this field "
            "if you want to evaluate incrementally, for example in a streaming "
            "scenario. Omit or set to null to begin a fresh evaluation. "
        )
    )

    semantics_by_default: int = Field(
        default=-1,
        description=(
            "Default decision semantics when an event matches neither "
            "a permission nor a prohibition. Use 1 for permitted-by-default, "
            "-1 for prohibited-by-default, or 0 for unspecified-by-default. "
            "Default is -1."
        )
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "policy": "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n<http://example.com/policy:6161>\n  a odrl:Set ;\n  odrl:permission [\n    odrl:action [\n      rdf:value odrl:print ;\n      odrl:refinement [\n        odrl:leftOperand odrl:resolution ;\n        odrl:operator odrl:lteq ;\n        odrl:rightOperand 1200 ;\n        odrl:unit \"http://dbpedia.org/resource/Dots_per_inch\"^^xsd:string\n      ]\n    ] ;\n    odrl:assignee <http://example.com/org:John> ;\n    odrl:target <http://example.com/document:1234> ;\n  ] ;\n  odrl:profile <http://example.com/odrl:profile:10> .",
                    "sotw": "http://www.w3.org/ns/odrl/2/dateTime,http://www.w3.org/ns/odrl/2/Party,http://www.w3.org/ns/odrl/2/Action,http://www.w3.org/ns/odrl/2/Asset,http://www.example.com/age,http://www.w3.org/ns/odrl/2/Action http://www.w3.org/ns/odrl/2/resolution,http://www.w3.org/ns/odrl/2/Party http://www.w3.org/ns/odrl/2/adminLevel\n2026-01-11T11:33:10.665638,http://example.com/org:John,http://www.w3.org/ns/odrl/2/print,http://example.com/document:1234,0,1190,\n2026-01-11T11:13:10.665638,http://example.com/org:John,http://www.w3.org/ns/odrl/2/print,http://example.com/document:1234,,1142,12"
                },
                {
                    "policy": "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n<http://example.com/policy:6161>\n  a odrl:Set ;\n  odrl:permission [\n    odrl:action [\n      rdf:value odrl:print ;\n      odrl:refinement [\n        odrl:leftOperand odrl:resolution ;\n        odrl:operator odrl:lteq ;\n        odrl:rightOperand 1200 ;\n        odrl:unit \"http://dbpedia.org/resource/Dots_per_inch\"^^xsd:string\n      ]\n    ] ;\n    odrl:assignee <http://example.com/org:John> ;\n    odrl:target <http://example.com/document:1234> ;\n    odrl:constraint [\n      a odrl:Constraint ;\n      odrl:leftOperand <http://www.w3.org/ns/odrl/2/dateTime> ;\n      odrl:operator odrl:lteq ;\n      odrl:rightOperand \"2026-02-09T12:20:59Z\"^^xsd:dateTime\n    ] ;\n    odrl:duty [\n      odrl:action [\n        rdf:value odrl:compensate ;\n        odrl:refinement [\n          odrl:leftOperand odrl:payAmount ;\n          odrl:operator odrl:eq ;\n          odrl:rightOperand 50 ;\n        ]\n      ] ;\n      odrl:consequence [\n        odrl:action [\n          rdf:value odrl:watermark ;\n          odrl:target <http://example.com/document:1234> ;\n        ] ;\n      ]\n    ]\n  ] ;\n  odrl:permission [\n    odrl:action odrl:create ;\n    odrl:assignee [\n      odrl:source <http://example.com/org:AccountManager> ;\n      odrl:refinement [\n        odrl:leftOperand odrl:adminLevel ;\n        odrl:operator odrl:gt ;\n        odrl:rightOperand 10 ;\n      ] ;\n    ] ;\n    odrl:target <http://example.com/document:1234> ;\n    odrl:constraint [\n      a odrl:Constraint ;\n      odrl:leftOperand <http://www.example.com/age> ;\n      odrl:operator odrl:lt ;\n      odrl:rightOperand 70 ;\n    ] ;\n    odrl:constraint [\n      a odrl:Constraint ;\n      odrl:leftOperand odrl:dateTime ;\n      odrl:operator odrl:lt ;\n      odrl:rightOperand \"2027-01-11T11:13:10.665638\" ;\n    ]\n  ] ;\n  odrl:permission [\n    odrl:action odrl:compensate ;\n  ] ;\n  odrl:permission [\n    odrl:action odrl:watermark ;\n  ] ;\n  odrl:profile <http://example.com/odrl:profile:10> .",
                    "sotw": "http://www.w3.org/ns/odrl/2/dateTime,http://www.w3.org/ns/odrl/2/Party,http://www.w3.org/ns/odrl/2/Action,http://www.w3.org/ns/odrl/2/Asset,http://www.example.com/age,http://www.w3.org/ns/odrl/2/Action http://www.w3.org/ns/odrl/2/resolution,http://www.w3.org/ns/odrl/2/Party http://www.w3.org/ns/odrl/2/adminLevel,http://www.w3.org/ns/odrl/2/payAmount\n2026-01-11T11:32:10.665638,http://example.com/org:John,http://www.w3.org/ns/odrl/2/compensate,http://example.com/document:1234,0,,,50\n2026-01-11T11:23:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,-24,,86,\n2026-01-11T11:13:10.665638,http://example.com/org:John,http://www.w3.org/ns/odrl/2/print,http://example.com/document:1234,,1142,,\n2026-01-11T11:03:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,15,49,68,\n2026-01-11T10:53:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,-24,,72,\n2026-01-11T10:43:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,66,,61,\n2026-01-11T10:33:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,4,57,24,\n2026-01-11T10:23:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,-22,63,26,\n2026-01-11T10:13:10.665638,http://example.com/org:AccountManager,http://www.w3.org/ns/odrl/2/create,http://example.com/document:1234,29,58,93,"
                }
            ]
        }
    )


class EvaluateResponse(BaseModel):
    evaluation_state: Any = Field(
        description=(
            "The Evaluation State object in JSON format. "
            "It contains information that can be used to restart evaluation on newer States of the World if "
            "the evaluation is done in batches or streaming."
        )
    )
    valid: bool = Field(
        description=(
            "True if the State of the World is compliant (valid), or False if the State of the World is not compliant (invalid). "
        )
    )
    rows_violating_permissions: list[int] = Field(
        description=(
            "The list of row indexes of rows that do not match any permission. "
        )
    )
    rows_violating_prohibitions: list[int] = Field(
        description=(
            "The list of row indexes of rows that match one or more prohibitions. "
        )
    )
    obligations_not_satisfied: list[Any] = Field(
        description=(
            "The list of unmet obligations that have not been satisfied in the State of the World. "
        )
    )
    unfulfilled_duties: list[Any] = Field(
        description=(
            "The list of required duties that have not been satisfied in the State of the World. "
        )
    )
    unfulfilled_consequences: list[Any]  = Field(
        description=(
            "The list of required consequences that have not been satisfied in the State of the World. "
        )
    )
    unfulfilled_remedies: list[Any] = Field(
        description=(
            "The list of required remedies that have not been satisfied in the State of the World. "
        )
    )

class PolicyFeaturesRequest(BaseModel):
    policy: str = Field(
        description=(
            "An ODRL policy serialized as a string. "
            "All major RDF serialisations like Turtle (TTL) and JSON-LD are supported. "
        )
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "policy": "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .\n@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n<http://example.com/policy:6161>\n  a odrl:Set ;\n  odrl:permission [\n    odrl:action [\n      rdf:value odrl:print ;\n      odrl:refinement [\n        odrl:leftOperand odrl:resolution ;\n        odrl:operator odrl:lteq ;\n        odrl:rightOperand 1200 ;\n        odrl:unit \"http://dbpedia.org/resource/Dots_per_inch\"^^xsd:string\n      ]\n    ] ;\n    odrl:assignee <http://example.com/org:John> ;\n    odrl:target <http://example.com/document:1234> ;\n  ] ;\n  odrl:profile <http://example.com/odrl:profile:10> ."
                },
                {
                    "policy": "{\n  \"permission\": [\n    {\n      \"action\": {\n        \"source\": \"https://w3id.org/dpv/owl#Access\",\n        \"refinement\": [\n          {\n            \"leftOperand\": \"hasStartTime\",\n            \"operator\": \"http://www.w3.org/ns/odrl/2/gteq\",\n            \"rightOperand\": \"2026-07-01\"\n          },\n          {\n            \"leftOperand\": \"hasFinishTime\",\n            \"operator\": \"http://www.w3.org/ns/odrl/2/lteq\",\n            \"rightOperand\": \"2026-07-31\"\n          }\n        ]\n      },\n      \"assignee\": {\n        \"@type\": \"PartyCollection\",\n        \"source\": \"https://w3id.org/dpv/owl#LegalEntity\",\n        \"refinement\": [\n          {\n            \"leftOperand\": \"hasName\",\n            \"operator\": \"http://www.w3.org/ns/odrl/2/eq\",\n            \"rightOperand\": \"GATE\"\n          },\n          {\n            \"leftOperand\": \"hasAddress\",\n            \"operator\": \"http://www.w3.org/ns/odrl/2/eq\",\n            \"rightOperand\": \"Gate Street 123\"\n          }\n        ]\n      },\n      \"target\": \"http://example.org/datasets/economicIndicators\",\n      \"constraint\": [\n        {\n          \"and\": [\n            {\n              \"leftOperand\": \"purpose\",\n              \"operator\": \"http://www.w3.org/ns/odrl/2/eq\",\n              \"rightOperand\": \"https://w3id.org/dpv/owl#AcademicResearch\"\n            },\n            {\n              \"leftOperand\": \"isMonitoredBy\",\n              \"operator\": \"http://www.w3.org/ns/odrl/2/eq\",\n              \"rightOperand\": \"Sofia University\"\n            },\n            {\n              \"leftOperand\": \"Location\",\n              \"operator\": \"http://www.w3.org/ns/odrl/2/eq\",\n              \"rightOperand\": \"Sofia\"\n            },\n            {\n              \"leftOperand\": \"http://www.w3.org/ns/odrl/2/dateTime\",\n              \"operator\": \"http://www.w3.org/ns/odrl/2/lteq\",\n              \"rightOperand\": \"2026-12-31\"\n            }\n          ]\n        }\n      ]\n    }\n  ],\n  \"uid\": \"http://example.org/policy-f79c55f9-f95b-43c6-ab88-c0d32fe2980b\",\n  \"@context\": [\n    \"http://www.w3.org/ns/odrl.jsonld\",\n    {\n      \"dcat\": \"http://www.w3.org/ns/dcat#\",\n      \"dpv\": \"https://w3id.org/dpv/dpv-owl#\"\n    }\n  ],\n  \"@type\": \"Policy\"\n}"
                }
            ]
        }
    )

class PolicyFeaturesResponse(BaseModel):
    features: list[dict] = Field(
        description=(
            "The list of unique policy features extracted from the policy. "
            "Each feature is defined by its IRI and provides an indication of its expected datatype."
        )
    )

class ValidateODRLRequest(BaseModel):
    odrl: str = Field(
        description=(
            "An ODRL policy serialized as a string. "
            "All major RDF serialisations like Turtle (TTL), JSON-LD and RDF/XML are supported."
        )
    )

    atomic_only: bool = Field(
        default=False,
        description=(
            "If true, validate only policies in the stricter, atomic format."
        )
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "odrl": '{\n'
                        '  "@context": "http://www.w3.org/ns/odrl.jsonld",\n'
                        '  "@type": "Set",\n'
                        '  "uid": "http://example.com/policy:1010",\n'
                        '  "permission": [{\n'
                        '    "target": "http://example.com/asset:9898.movie",\n'
                        '    "action": "use"\n'
                        '  }]\n'
                        '}',
                "atomic_only": False
            }
        }
    )


class ValidateODRLResponse(BaseModel):
    result: dict = Field(
        description=(
            "The validation result returned by validate_ODRL_from_string(). "
            "It contains a dictionary with RDF and ODRL validity information, errors, warnings, "
            "and, when applicable, SHACL validation details and ODRL statistics. "
            "The boolean value is_valid_RDF and is_valid_ODRL describe whether the string passed "
            "as an input contains valid RDF triples, and contains a valid ODRL policy, respectively. "
        )
    )

class EvaluateAccessRequest(BaseModel):
    access_request: dict[str, Any] = Field(
        description=(
             "A prospective access request represented as a JSON object. "
            "The keys should be ODRL feature IRIs, such as Action, Party, "
            "Asset, or other left operand features referenced by the policy. "
            "You may provide a list of values for one feature to evaluate "
            "multiple candidate values. Only one feature may contain a list. "
            "Alternatively, omit the Action feature to evaluate all actions "
            "specified in the policy."
        )
    )

    policy: str = Field(
        description=(
            "An ODRL policy serialized as a string. "
            "All major RDF serialisations like Turtle (TTL) and JSON-LD are supported."
        )
    )

    state_of_the_world: str | None = Field(
        default=None,
        description=(
            "Optional State of the World object (log of events) in CSV format "
            "serialized as a string. If supplied, it is used to establish the "
            "fulfillment of duties before evaluating the access request."
        )
    )

    evaluation_state: dict | None = Field(
        default=None,
        description=(
            "Optional Evaluation State returned by a previous evaluation. "
            "If supplied, evaluation resumes from this state instead of "
            "evaluating the State of the World, this is only needed if processing streams of events for the state of the world."
        )
    )

    semantics_for_duties: int = Field(
        default=1,
        description=(
            "How duties affect access requests. Use 1 to accept a request "
            "subject to duties being fulfilled, or -1 to reject unless duties "
            "are already satisfied. Default is 1."
        )
    )

    semantics_by_default: int = Field(
        default=-1,
        description=(
            "Default decision semantics when the request matches neither a "
            "permission nor a prohibition. Use 1 for permitted-by-default, "
            "-1 for prohibited-by-default, or 0 for unspecified-by-default. Default is -1."
        )
    )

    reasoning: bool = Field(
        default=True,
        description=(
            "Whether ontology-based reasoning should be used when matching "
            "the access request against the policy. Default is true."
        )
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "policy": (
                        "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n"
                        "\n"
                        "<http://example.com/policy:1010>\n"
                        "  a odrl:Set ;\n"
                        "  odrl:permission [\n"
                        "    odrl:action odrl:use ;\n"
                        "    odrl:target <http://example.com/asset:9898.movie>\n"
                        "  ] ."
                    ),
                    "access_request": {
                        "http://www.w3.org/ns/odrl/2/Action": (
                            "http://www.w3.org/ns/odrl/2/play"
                        ),
                        "http://www.w3.org/ns/odrl/2/Asset": (
                            "http://example.com/asset:9898.movie"
                        ),
                    },
                    "semantics_for_duties": 1,
                    "semantics_by_default": -1,
                    "reasoning": True,
                },
                {
                    "policy": (
                        "@prefix odrl: <http://www.w3.org/ns/odrl/2/> .\n"
                        "<http://example.com/policy:1010>\n"
                        "  a odrl:Set ;\n"
                        "  odrl:permission [\n"
                        "    odrl:action odrl:use ;\n"
                        "    odrl:target <http://example.com/asset:9898.movie>\n"
                        "  ] ."
                    ),
                    "access_request": {
                        "http://www.w3.org/ns/odrl/2/Action": [
                            "http://www.w3.org/ns/odrl/2/use",
                            "http://www.w3.org/ns/odrl/2/print",
                            "http://www.w3.org/ns/odrl/2/delete"
                        ],
                        "http://www.w3.org/ns/odrl/2/Asset": (
                            "http://example.com/asset:9898.movie"
                        )
                    }
                }
            ]
        }
    )


class EvaluateAccessResponse(BaseModel):
    permissions_matched: list[Any] = Field(
        description=(
            "Permission rules from the policy that matched the access request."
        )
    )

    prohibitions_matched: list[Any] = Field(
        description=(
            "Prohibition rules from the policy that matched the access request."
        )
    )

    accept_decision: bool | None = Field(
        description=(
            "The resulting access decision. True means the request is accepted, "
            "False means it is rejected, and null means the decision is "
            "unspecified under unspecified-by-default semantics, or because a conflict invalidates the policy."
        )
    )

    accept_explanation: list[str] = Field(
        description=(
            "Human-readable explanations describing why the access request "
            "was accepted, rejected, or left unspecified."
        )
    )


class CandidateEvaluationResponse(BaseModel):
    candidate_feature: str = Field(
        description="The feature being tested."
    )

    candidate_value: Any = Field(
        description="The candidate value being evaluated."
    )

    accept_decision: bool | None = Field(
        description=(
            "The resulting access decision for this candidate value. "
            "True means accepted, False means rejected, and null means unspecified."
        )
    )

    full_report: EvaluateAccessResponse = Field(
        description=(
            "The complete evaluation report for this candidate value."
        )
    )