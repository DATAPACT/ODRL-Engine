# OVAL Evaluator User Guide

These guides explains how to use the OVAL evaluator. The main inputs for the Evaluation functions are:
* An ODRL Policy
* A State of the World CSV file (described below, optional for Access Control evaluation)
* An Access Request JSON object (described below, only for Access Control evaluation)
* Optionally, an Evaluation State file (described below)

Several features, like reasoning and dynamic profile/ontology loading can be disabled, if not required, to increase performance.

#### Support for non-atomic ODRL Policies

The evaluator can ingest [non-atomic ODRL Policies](https://www.w3.org/TR/odrl-model/#composition), with the following semantics:
* Composite policies. Composite ODRL policies contain multiple actions/assets/parties for the same rule. 
The Evaluator interprets them in the natural way according to their atomic decomposition.
* Compact policies. Compact ODRL policies define some among actions/assets/parties at the policy level. When evaluating
a compact policy, the evaluator will behave as follows. Each component (action, assignee, target) defined at policy level
is propagated to each rule that does not define such component. If a rule defines such component, it is not affected by  
what is defined at policy level. This allows policy level component definitions to be used effectively as "default" values,
but rules can override them if necessary.

#### Reasoning

Unless disabled (disabling the `reasoning` flag in the evaluator functions, the OVAL evaluator will include reasoning.
Included modes of reasoning are `odrl:includedIn` and `odrl:partOf`, these allow you to specify sub-actions, or 
members of parties or assets. Currently, this is limited to the action, assignee and target components of a rule, and
do not affect Left Operands. 

The main mechanism to include ontologies in the evaluation is to define them as profiles of the policy. For each profile
URL X that a policy has, the default behaviour of OVAL is to try to look for resource X on the web and, if it resolves as
an ontology, include it in the evaluation (see test cases starting with name `profile_loading` for examples). Ontologies
can also be specified as a list of local files to load, or rdflib graph objects. If no local file is specified
OVAL will load the ODRL 2.2 profile by default. 

Any ontological information in the policy itself will also be considered. This is a convenience feature to be able to process both a policy and an ontology with a single RDF file.
For example, a policy could also contain information about new actions, and which super-actions they are included in, and
which parties or assets are part of collections.

#### Data Format of a State of the World

States of the World objects must be CSV files containing a number of columns matching the components and left operands
used in the policy. The GUI and API have methods to compute the list of the column names that should appear in the 
State of the World. Note that some of the column names include a space in the name, which must be preserved. 
The order of the columns does not matter. If a column does not appear in the State of the World Object, 
the evaluator will assume all values are null for that feature.

Cells in the CSV file must contain either identifiers (strings or IRIs), numbers, or dates.
Please see the [Evaluator Feature Support](../../../documentation/evaluator_feature_support.md) for more details on the supported
ODRL features and the support for those data types.

#### Data Format of an Access Request Object

An access request object is a json object with a number of keys, representing rule components (like asset, action and party)
and left operands, the values of such keys is the actual value for the specific request. Intuitively, the keys are equivalent
to the column names of the State of the World object described above, and the values are the values you would add to a row.

For example, the following is an access request to perform action `play` on a specific movie. Every feature that is
not specified in the access request is assumed to be null, with the exception of `dateTime`, which, if unspecified
is assumed to be the current time. This model the fact that an access request is interpreted as asking for permission
to do a certain action "now".

```
{
  "http://www.w3.org/ns/odrl/2/Action": "http://www.w3.org/ns/odrl/2/play",
  "http://www.w3.org/ns/odrl/2/Asset": "http://example.com/asset:9898.movie"
}
```

@ Testing multiple values in an access request:

You can test multiple possible values for a feature by assigning a **list of values** to that feature directly in the `access_request` dictionary. The evaluator will run a separate evaluation for each value in the list. For example, to test whether different actions are permitted for a particular asset, you could provide:

```
{
  "asset": "example_asset",
  "action": ["read", "write", "delete"]
}
```

The evaluator will test the request three times, once with each action. **Only one feature in an access request may contain a list of values.** Using lists for multiple features in the same request is not supported, because the evaluator does not automatically generate combinations of values across different features.

Alternatively, you can test multiple values by using the `candidate_feature` and `candidate_objects` function arguments. These allow you to specify the feature to test and the list of candidate values explicitly, rather than placing the list in the request object.

@ Default action testing

If the access request does not specify a value for the action feature, the evaluator automatically tests **all actions defined in the policy**. This allows you to find out which of the policy's actions would be accepted for the other features specified in your request. You do not need to provide an action list yourself in this case.

@ Understanding the results when testing multiple values

Whenever multiple values are tested, the evaluator returns a **list of result dictionaries**, rather than a single result dictionary. Each element of the list corresponds to one candidate value and contains four fields:

- `candidate_feature`: the feature being tested.
- `candidate_value`: the particular value tested.
- `accept_decision`: the resulting decision for that value.
- `full_report`: the complete evaluation report, including additional details explaining the decision.

You can therefore inspect the overall list to compare decisions across candidate values, or examine an individual element's `full_report` to understand the reasoning behind a particular decision.

#### Data Format of the Evaluation State File

An Evaluation State file is created automatically after every evaluation. It is essentially a copy of the policy, in JSON
format, annotated with additional information, such as whether a rule matched an event, when, or whether an obligation/consequence/remedy
is flagged as being required for compliance. This Evaluation State file is only needed if you want to evaluate compliance
over a stream of events. In this case, there is no need to re-evaluate old events, and you can continue evaluation on new
events by adding the latest Evaluation State object as an optional input to the next evaluation. Using this approach, you
can evaluate one event at a time, and the result will be the same as if you had evaluated all events at once.
This assumes that events are evaluated in chronological order.

#### Data Format of Sets

Sets in Right Operands should be defined using RDF Lists ([see this for an example](../../../test_cases/evaluation/monitoring_compliant/listRightOperand1.ttl)).
The ODRL Evaluator also supports an alternative string encoding of a set as a convenience feature. This convenience format can be used both in  
policies and in states of the world/access requests.

Using this encoding sets can be expressed as space separated strings, or strings separated with the `|` delimiter.
For example, the following define sets over strings and IRIs, the first and second containing 
string `apple`, and the third the IRI `https://example.org/apple`
```
"apple orange tree"
```
```
"apple|orange|tree"
```
```
"https://example.org/apple https://example.org/orange https://example.org/tree"
```

#### Treatment of Null Values

The formal semantics that OVAL uses treats null values as values that make every constraint evaluation fail. A null
value is not interpreted as a missing value / an unkonwn value, but as a separate value different from the normal domain
of the Left Operand or constraint component.

In Access Control mode, if a match with a rule is not found, the evaluator will attempt to match it treating the null
value as an unknown. This time, an unknown value can match any constraint. The report will thus contain information on
which rules were not matched, but could potentially match if some null values were to be specified. 

Note 1: A non-intuitive special case happens when using this feature in conjunction with a XONE logic constraint, as a null value being specified 
could actually make a rule that matched, not match anymore (which does not happen for the other constraint types). 

Note 2: When reporting on conditions on null values that would cause a rule to match, OVAL does not check whether such
expression of conditions is satisfiable. For example, it could report that a permission would match if the "price" LeftOperand
is > than 10 and also < 5, even though it is impossible to satisfy both conditions in the same request.

#### Semantics Options

* Events that are neither permitted nor prohibited are regulated by the `semantics_by_default` parameter. The default is `-1`
that is, prohibited-by-default, which implies events are prohibited unless explicitly permitted. 
If set to `1` permitted-by-default semantics is used, which means events are always permitted unless 1) explicitly prohibited or
if 2) there is a permission that explicitly permits them, but that permission lists a duty that is not satisfied.

#### Guides List

The evaluation guides provided are:

* Evaluating a Policy For Access Control Through the GUI
* Evaluating a Policy For Access Control Through the API
* Evaluating a Policy For Access Control Programmatically through Python
* Evaluating a Policy for Monitoring Through the GUI
* Evaluating a Policy for Monitoring Through the API
* Evaluating a Policy for Monitoring Programmatically through Python


## Evaluating a Policy For Access Control Through the GUI

_Last Updated 28/08/2026_

After installation, open the Access Request Evaluator app (by default http://localhost:8031/evaluator-of-access-requests/ on a localhost docker deployment)
 
1) Upload an ODRL Policy
2) Optionally, set the desired semantics for duties and unregulated events.
3) Optionally, upload a State of the World object if you want to factor in previously executed duties.
4) Fill in the `Access Request Form`, to specify the action you want permission for.
5) As an alternative to 3), you can upload an access request as a JSON file.
![Access Control Evaluator screen](screenshot_ac_1.png)
6) Press the `Evaluate Access Request` button
7) The result of the evaluation of the access request will be shown below. Green and Red reports signify permissions
or prohibitions that directly affect your request. Yellow reports signify permissions and prohibitions that might
affect your access request, depending on certain conditions. For example, a prohibition might only apply if the value
of a feature you left blank has a value sufficiently low, or a permission might apply only if you are going to fulfill
a certain duty.
8) Optionally you can also click on the `Add to State of the World` button to record that the action you are requesting permission
for has now been performed. You can do this to record performing a duty action, before checking if this allows you to 
exercise a permission with duties. 
![Access Control Evaluator screen](screenshot_ac_2.png)

## Evaluating a Policy For Access Control Through the API

_Last Updated 28/08/2026_

* Obtain the Request Access JSON file, and the Policy file. You can set other optional values, like a State of the World file 
to provide evidence of previous duty fulfillments, an Evaluation State if you are doing streaming of States of the World. 
Optionally, you can change the default semantics for unregulated events, for dealing with unfulfilled duties, and for reasoning. 
See the "Reasoning" section above for more details.
* You can try an API call using the Swagger API (http://localhost:8031/api/docs on a localhost docker installation), 
or by directly calling the API (http://localhost:8031/api/evaluate_access_request).
* Pass the string content of the inputs in the respective fields.
* The API call will return a JSON object as a return value, with details about the evaluation. The decision can be found in the
`accept_decision` field, that is either true or false, for accept or reject, or None if a decision cannot be reached/is unspecified in the policy.

Please see the [Swagger documentation](https://dips.soton.ac.uk/odrl-engine/api/docs#/default/evaluate_access_request_evaluate_access_request_post) for more details on the inputs and outputs of functions, the schema of the datatypes
and examples.

## Evaluating a Policy For Access Control Programmatically through Python

_Last Updated 26/08/2026_

* Obtain the Policy file, the access request JSON file, (optionally) State of the World file and (optionally) Evaluation State file to be used as inputs.
* Make sure you have Python and all the modules of requirements.txt available.
* Clone the project and in your python function import the `ODRL_Evaluator.py` script
* Call the function `ODRL_Evaluator.evaluate_ODRL_access_request_from_files`. This function takes, at a minimum
the JSON access request object as `access_request_file` and the ODRL policy file as `policy_file`. Optional parameters
like `semantics_by_default` can also be set.
* Call function `evaluate_ODRL_access_request_from_strings` if you want to pass raw strings as input.

## Evaluating a Policy for Monitoring Through the GUI

_Last Updated 25/08/2026_

A video walktrough of this example is available [here](../../../resources/Policy_Evaluation_Demo_July_2026.mp4).

You try a live version on on [DIPS](https://dips.soton.ac.uk/odrl-engine/odrl-engine-dashboard/).

* After installation, open the Monitoring Evaluator app (by default http://localhost:8031/evaluator-for-monitoring/ on a localhost docker deployment)
![Evaluator screen](screenshot_1.png)
* Change the semantics by default toggle if you want to use permission-by-default semantics
* Click the "Upload" button under "ODRL Policy" and upload an RDF file containing an ODRL policy 
(in any RDF serialisation), for example [this policy](../../../test_cases/evaluation/monitoring_non_compliant/constraints1.ttl)
![Evaluator screen with policy uploaded](screenshot_2.png)
* Optionally, view the required features for this policy. These are the column names that the evaluator
will look for in the State of the World to evaluate the log of events.
![Evaluator screen with expected column names](screenshot_3.png)
* Click the "Upload" button under "State of the World" and upload a CSV file containing the State of the World with the
required column names (the order of the columns does not matter, and there can be extra columns). The State of the World
from the example can be found [here](../../../test_cases/evaluation/monitoring_non_compliant/constraints1.csv).
![Evaluator screen with state of the world uploaded](screenshot_4.png)
* Click the "Evaluate Policy" button. The result of the evaluation will be displayed below. If there are violations, the
list of events violating a given type of rule will be displayed as a list of indexes (the indexes of the violating rows).
If there are rules that are violated, like missing obligations, these will also be displayed below.
![Evaluation screen with evaluation result](screenshot_5.png)

## Evaluating a Policy Through the API

_Last Updated 25/08/2026_

* Obtain the Policy file, State of the World file and (optionally) Evaluation State file to be used as inputs.
* You can try an API call using the Swagger API (http://localhost:8031/api/docs on a localhost docker installation), 
or by directly calling the API (http://localhost:8031/api/evaluate_policy_on_sotw)
* Pass the string content of the Policy file, State of the World file and (optionally) Evaluation State file
as the `policy`, `sotw` and `evaluation_state` fields (respectively) of the request object. Other optional parameters can be set such as `semantics_by_default`.
* The API call will return a JSON object as a return value, and the boolean result of the compliance check can be found
in the `valid` field.

Please see the [Swagger documentation](https://dips.soton.ac.uk/odrl-engine/api/docs#/default/evaluate_policy_on_sotw_evaluate_policy_on_sotw_post) for more details on the inputs and outputs of functions, the schema of the datatypes
and examples.

## Evaluating a Policy Programmatically through Python

_Last Updated 25/08/2026_

* Obtain the Policy file, State of the World file and (optionally) Evaluation State file to be used as inputs.
* Make sure you have Python and all the modules of requirements.txt available.
* Clone the project and in your python function import the `ODRL_Evaluator.py` script
* Call the function `ODRL_Evaluator.evaluate_ODRL_from_files` with the path to the policy file, State of the World file
  (and optionally Evaluation State file) as input. Other optional parameters can be set such as `semantics_by_default`.
* Call function `evaluate_ODRL_from_strings` if you want to pass raw strings as input.