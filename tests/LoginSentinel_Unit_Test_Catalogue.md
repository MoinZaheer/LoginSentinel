# LoginSentinel — Test Catalogue

**Module:** CSY3056 — Development Operations and Software Testing  
**Scope:** Detection engine, dataset validation and FastAPI endpoints  
**Status:** Test plan. Record execution results separately.

## How to use this catalogue

- Implement unit tests in `tests/test_unit.py` with pytest.
- Use Arrange–Act–Assert. Supply synthetic inputs directly to functions; avoid dependence on the actual project datasets in unit tests.
- Parameterise repeated cases, particularly score and classification tests. Some scenarios intentionally overlap and can share one test with multiple assertions.
- Tick Done after implementing and running a test; record the outcome separately. Do not mark a failed test as passed.
- Cases labelled **Future** require validation or error handling not yet implemented. Use them to drive subsequent implementation through TDD.
- Keep genuine regression tests for the IP blocklist and recognised-country scoring defects. Test the actual interaction of datasets and checks in integration testing.

Run from the repository root:

```bash
python -m pytest tests/test_unit.py -v
```

## 1. `check_device()`

Determine whether the device is known (FR06).

| ID | Scenario | Known devices | Submitted device | Expected | Done |
|---|---|---|---|---|---|
| UT01 | Recognised device | `["device_001", "device_002"]` | `device_001` | `True` | ☐ |
| UT02 | Unrecognised device | `["device_001"]` | `device_003` | `False` | ☐ |
| UT03 | Empty history | `[]` | `device_001` | `False` | ☐ |

## 2. `check_country()`

Determine whether the country is known (FR07).

| ID | Scenario | Known countries | Submitted country | Expected | Done |
|---|---|---|---|---|---|
| UT04 | Recognised country | `["GB", "FR"]` | `GB` | `True` | ☐ |
| UT05 | Unrecognised country | `["GB", "FR"]` | `DE` | `False` | ☐ |
| UT06 | Empty history | `[]` | `GB` | `False` | ☐ |

## 3. `check_ip()`

Determine whether a submitted address appears in the list (FR08). IPv6 normalisation is a later validation concern.

| ID | Scenario | Blocked IPs | Submitted IP | Expected | Done |
|---|---|---|---|---|---|
| UT07 | Blocklisted IPv4 | `["192.0.2.50"]` | `192.0.2.50` | `True` | ☐ |
| UT08 | Non-blocklisted IPv4 | `["192.0.2.50"]` | `192.0.2.10` | `False` | ☐ |
| UT09 | Empty blocklist | `[]` | `192.0.2.50` | `False` | ☐ |
| UT10 | Blocklisted IPv6 | `["2001:db8::1"]` | `2001:db8::1` | `True` | ☐ |
| UT11 | Non-blocklisted IPv6 | `["2001:db8::1"]` | `2001:db8::2` | `False` | ☐ |

## 4. `check_failed_attempts()`

Retrieve the count from `login_data`, not the historical profile (FR05).

| ID | Scenario | Value in login_data | Expected | Done |
|---|---|---|---|---|
| UT12 | No attempts | {"recent_failed_attempts": 0} | `0` | ☐ |
| UT13 | Small count | {"recent_failed_attempts": 2} | `2` | ☐ |
| UT14 | Multiple attempts | {"recent_failed_attempts": 4} | `4` | ☐ |
| UT15 | Excessive attempts | {"recent_failed_attempts": 5} | `5` | ☐ |
| UT16 | Large count | {"recent_failed_attempts": 100} | `100` | ☐ |
| UT17 | Missing field | `{}` | `KeyError` | ☐ |

## 5. `get_user_profile()`

Retrieve the matching historical profile (FR03, FR04). Use a synthetic dictionary with distinct profiles for at least two users.

| ID | Scenario | Expected | Done |
|---|---|---|---|
| UT18 | First user exists | Correct first profile | ☐ |
| UT19 | Another user exists | Correct second profile, not first | ☐ |
| UT20 | Unknown user | `KeyError` | ☐ |
| UT21 | Empty profile dictionary | `KeyError` | ☐ |

## 6. `calculate_risk_score()`

Calculate the total and return `(score, reasons)` (FR05–FR09, FR11; BR01–BR06).

### A. Boundary value analysis

Known device and country, non-blocklisted IP for every case.

| ID | Failed attempts | Expected score | Expected reasons | Done |
|---|---:|---:|---|---|
| UT22 | 0 | 0 | `[]` | ☐ |
| UT23 | 1 | 0 | `[]` | ☐ |
| UT24 | 2 | 0 | `[]` | ☐ |
| UT25 | 3 | 20 | Multiple recent failed attempts (3) | ☐ |
| UT26 | 4 | 20 | Multiple recent failed attempts (4) | ☐ |
| UT27 | 5 | 40 | Excessive recent failed login attempts (5) | ☐ |
| UT28 | 6 | 40 | Excessive recent failed login attempts (6) | ☐ |
| UT29 | 100 | 40 | Excessive recent failed login attempts (100) | ☐ |

### B. All representative risk combinations

Device/country `True` means recognised; IP `True` means blocklisted. Verify the reason list as well as the score. UT38–UT39 include the previous recognised-country scoring defect; retain the relevant regression cases.

| ID | Attempts | Device known | Country known | IP blocked | Expected score | Done |
|---|---:|---|---|---|---:|---|
| UT30 | 0 | True | True | False | 0 | ☐ |
| UT31 | 0 | False | True | False | 25 | ☐ |
| UT32 | 0 | True | False | False | 25 | ☐ |
| UT33 | 0 | False | False | False | 50 | ☐ |
| UT34 | 3 | True | True | False | 20 | ☐ |
| UT35 | 3 | False | True | False | 45 | ☐ |
| UT36 | 3 | True | False | False | 45 | ☐ |
| UT37 | 3 | False | False | False | 70 | ☐ |
| UT38 | 5 | True | True | False | 40 | ☐ |
| UT39 | 5 | False | True | False | 65 | ☐ |
| UT40 | 5 | True | False | False | 65 | ☐ |
| UT41 | 5 | False | False | False | 90 | ☐ |
| UT42 | 0 | True | True | True | 100 | ☐ |
| UT43 | 0 | False | True | True | 100 | ☐ |
| UT44 | 0 | True | False | True | 100 | ☐ |
| UT45 | 0 | False | False | True | 100 | ☐ |
| UT46 | 3 | True | True | True | 100 | ☐ |
| UT47 | 3 | False | True | True | 100 | ☐ |
| UT48 | 3 | True | False | True | 100 | ☐ |
| UT49 | 3 | False | False | True | 100 | ☐ |
| UT50 | 5 | True | True | True | 100 | ☐ |
| UT51 | 5 | False | True | True | 100 | ☐ |
| UT52 | 5 | True | False | True | 100 | ☐ |
| UT53 | 5 | False | False | True | 100 | ☐ |

### C. Detection reasons

Use exact reason text from the implementation; verify contents (and length) rather than ordering unless ordering is part of the response contract. No risk factors means `[]`.

| ID | Scenario | Expected reasons | Done |
|---|---|---|---|
| UT54 | No risk factors | `[]` | ☐ |
| UT55 | Unknown device only | Unrecognised Device | ☐ |
| UT56 | Unknown country only | Unrecognised Country | ☐ |
| UT57 | 3 failed attempts | Multiple recent failed attempts (3) | ☐ |
| UT58 | 5 failed attempts | Excessive recent failed login attempts (5) | ☐ |
| UT59 | Unknown device and country | Both unrecognised reasons | ☐ |
| UT60 | All ordinary risk factors (5 attempts) | Unrecognised Device; Unrecognised Country; Excessive recent failed login attempts (5) | ☐ |
| UT61 | Blocked IP only | Blocked IP address | ☐ |
| UT62 | Blocked IP plus all ordinary factors (5 attempts) | All four reasons; score 100 (**currently expected to fail** due to early return; FR11 requires all detected factors) | ☐ |

## 7. `risk_assessment()`

Return `(risk_level, decision)` (FR10; BR07–BR09). Directly test classification boundaries even when not reachable by ordinary scoring.

| ID | Risk score | Expected level | Expected decision | Done |
|---|---|---|---|---|
| UT63 | 0 | LOW | ALLOW | ☐ |
| UT64 | 1 | LOW | ALLOW | ☐ |
| UT65 | 28 | LOW | ALLOW | ☐ |
| UT66 | 29 | LOW | ALLOW | ☐ |
| UT67 | 30 | MEDIUM | MFA | ☐ |
| UT68 | 31 | MEDIUM | MFA | ☐ |
| UT69 | 58 | MEDIUM | MFA | ☐ |
| UT70 | 59 | MEDIUM | MFA | ☐ |
| UT71 | 60 | HIGH | BLOCK | ☐ |
| UT72 | 61 | HIGH | BLOCK | ☐ |
| UT73 | 90 | HIGH | BLOCK | ☐ |
| UT74 | 99 | HIGH | BLOCK | ☐ |
| UT75 | 100 | HIGH | BLOCK | ☐ |
| UT76 | -1 | `ValueError` | N/A | ☐ |
| UT77 | 101 | `ValueError` | N/A | ☐ |

## 8. `load_user_profiles()`

Read and deserialize the profile JSON (FR03, FR04). Use temporary files or mock `open`; do not alter the actual dataset.

| ID | Scenario | Expected | When | Done |
|---|---|---|---|---|
| UT78 | Valid JSON with multiple profiles | Correct dictionary | Now | ☐ |
| UT79 | Valid empty profile dictionary | Empty dictionary | Now | ☐ |
| UT80 | Missing file | `FileNotFoundError` | Now | ☐ |
| UT81 | Malformed JSON | `json.JSONDecodeError` | Now | ☐ |
| UT82 | Incorrect top-level type | Reject dataset | Future | ☐ |
| UT83 | Missing `known_devices` | Reject dataset | Future | ☐ |
| UT84 | Missing `known_countries` | Reject dataset | Future | ☐ |
| UT85 | Incorrect field types | Reject dataset | Future | ☐ |

## 9. `load_blocked_ips()`

Return the IP list inside the JSON object (FR04, FR08). UT86 is a regression test for the previously observed dictionary/list mismatch.

| ID | Scenario | Expected | When | Done |
|---|---|---|---|---|
| UT86 | Valid JSON with blocked IPs | Correct Python list (assert type and contents) | Now | ☐ |
| UT87 | Valid empty blocklist | Empty list | Now | ☐ |
| UT88 | Missing file | `FileNotFoundError` | Now | ☐ |
| UT89 | Malformed JSON | `json.JSONDecodeError` | Now | ☐ |
| UT90 | Missing `blocked_ips` key | `InvalidDataError` | Now | ☐ |
| UT91 | Incorrect `blocked_ips` type | Reject dataset | Future | ☐ |
| UT92 | Invalid IP addresses in list | Reject dataset | Future | ☐ |

## 10. `detection_engine()` — integration testing

These 11 planned scenarios are separate from the 92 unit scenarios. In `tests/test_integration.py`, call `detection_engine(login_data)` with the real loaders, checks, scoring and assessment functions.

### A. Test setup

Use a fresh temporary `data/` directory for each case. Write these synthetic files unless the scenario specifies otherwise.

**`data/user_profiles.json`**

```json
{
  "user_001": {"known_devices": ["device_001"], "known_countries": ["GB"]},
  "user_002": {"known_devices": ["device_002"], "known_countries": ["FR"]}
}
```

**`data/blocked_ips.json`**

```json
{"blocked_ips": ["192.0.2.50"]}
```

Start each case with this login request and change only the fields listed. The second user's device and country should be unfamiliar to the first user.

```json
{
  "user_id": "user_001",
  "device_id": "device_001",
  "country": "GB",
  "ip_address": "192.0.2.10",
  "recent_failed_attempts": 0
}
```

### B. Expected responses

For IT01–IT08, assert that `user_id` equals `"user_001"` and check the other four fields below. Compare the sorted reason lists to allow different ordering while still detecting duplicates.

| ID | Scenario | Changes to the request | `risk_score` | `risk_level` | `decision` | `reasons` | Done |
|---|---|---|---:|---|---|---|---|
| IT01 | Normal login | None | 0 | LOW | ALLOW | `[]` | ☐ |
| IT02 | Unrecognised device | `device_id="device_002"` | 25 | LOW | ALLOW | `["Unrecognised Device"]` | ☐ |
| IT03 | Unrecognised country | `country="FR"` | 25 | LOW | ALLOW | `["Unrecognised Country"]` | ☐ |
| IT04 | Both unrecognised | `device_id="device_002"`, `country="FR"` | 50 | MEDIUM | MFA | `["Unrecognised Country", "Unrecognised Device"]` | ☐ |
| IT05 | Five failed attempts | `recent_failed_attempts=5` | 40 | MEDIUM | MFA | `["Excessive recent failed attempts (5)"]` | ☐ |
| IT06 | Five failed attempts and unknown device | `recent_failed_attempts=5`, `device_id="device_002"` | 65 | HIGH | BLOCK | `["Unrecognised Device", "Excessive recent failed attempts (5)"]` | ☐ |
| IT07 | Blocklisted IP only | `ip_address="192.0.2.50"` | 100 | HIGH | BLOCK | `["Blocked IP address"]` | ☐ |
| IT08 | Blocklisted IP with all other risk factors | `ip_address="192.0.2.50"`, `device_id="device_002"`, `country="FR"`, `recent_failed_attempts=5` | 100 | HIGH | BLOCK | `["Unrecognised Country", "Unrecognised Device", "Excessive recent failed attempts (5)", "Blocked IP address"]` | ☐ |

**Regression coverage.** IT07 checks that the IP lookup uses the list inside the JSON object. IT08 checks that the score override preserves all four reasons (FR11).

### C. Failure scenarios

Use `pytest.raises()` for the current exceptions. For IT10 and IT11, test each file separately while keeping the other valid. If validation changes the error response later, retain the requirement that none of these cases may return `ALLOW`.

| ID | Scenario | Change to the setup | Current expected exception | Done |
|---|---|---|---|---|
| IT09 | Unknown user | Set `user_id="user_099"` | `KeyError` | ☐ |
| IT10 | Missing dataset | Omit either `user_profiles.json` or `blocked_ips.json` | `FileNotFoundError` | ☐ |
| IT11 | Malformed dataset | Write an incomplete JSON object (`{`) to either file | `json.JSONDecodeError` | ☐ |

## 11. `process_value()` — scaffold placeholder

Not part of LoginSentinel functionality. Remove the scaffold function and update/remove the original placeholder test when no longer needed.

## Summary

| Function | Documented scenarios |
|---|---:|
| `check_device()` | 3 |
| `check_country()` | 3 |
| `check_ip()` | 5 |
| `check_failed_attempts()` | 6 |
| `get_user_profile()` | 4 |
| `calculate_risk_score()` | 41 |
| `risk_assessment()` | 15 |
| `load_user_profiles()` | 8 |
| `load_blocked_ips()` | 7 |
| **Total** | **92** |

These are documented scenarios, not necessarily distinct test functions. The 92 include 7 future dataset-validation cases. The separate [API test plan](#api-test-plan) covers request validation. No formal test execution results are recorded here.

## Progress checklist

- [ ] `check_device()` — 3 scenarios
- [ ] `check_country()` — 3 scenarios
- [ ] `check_ip()` — 5 scenarios
- [ ] `check_failed_attempts()` — 6 scenarios
- [ ] `get_user_profile()` — 4 scenarios
- [ ] `calculate_risk_score()` — 41 scenarios
- [ ] `risk_assessment()` — 15 scenarios
- [ ] `load_user_profiles()` — 8 scenarios
- [ ] `load_blocked_ips()` — 7 scenarios
- [ ] Integration and regression tests
- [ ] Validation and error handling using TDD
- [ ] Statement and branch coverage measurement

## Validation Tests

### 4.10 — Tests to write afterwards

Call `validate_user_profiles(profiles)` directly with a Python dictionary, except in UT93 where the input is a list. The validator raises `InvalidDataError` on failure and returns `None` on success. These cases expand UT82–UT85 and can run without files or fixtures.

Start each case with a fresh valid profile and change only the value described in the table.

```python
profiles = {
    "user_001": {
        "known_devices": ["device_001"],
        "known_countries": ["GB"]
    }
}
```

| ID | Scenario | Change to input | Expected result | Done |
|---|---|---|---|:---:|
| UT93 | Root is a list | Replace the entire input with `[]` | `InvalidDataError` | ☐ |
| UT94 | Empty user ID | Replace the user key with `""` | `InvalidDataError` | ☐ |
| UT95 | Whitespace-only user ID | Replace the user key with `"   "` | `InvalidDataError` | ☐ |
| UT96 | Null profile | Set the value of `user_001` to `None` | `InvalidDataError` | ☐ |
| UT97 | Missing devices | Remove `known_devices` | `InvalidDataError` | ☐ |
| UT98 | Missing countries | Remove `known_countries` | `InvalidDataError` | ☐ |
| UT99 | Devices supplied as a string | Set `known_devices` to `"device_001"` | `InvalidDataError` | ☐ |
| UT100 | Numeric device ID | Set `known_devices` to `[1]` | `InvalidDataError` | ☐ |
| UT101 | Empty device ID | Set `known_devices` to `[""]` | `InvalidDataError` | ☐ |
| UT102 | Countries supplied as a string | Set `known_countries` to `"GB"` | `InvalidDataError` | ☐ |
| UT103 | Three-letter code | Set `known_countries` to `["GBR"]` | `InvalidDataError` | ☐ |
| UT104 | Lowercase code | Set `known_countries` to `["gb"]` | `InvalidDataError` | ☐ |
| UT105 | Numeric country code | Set `known_countries` to `[1]` | `InvalidDataError` | ☐ |
| UT106 | Invalid second profile | Keep the first profile valid and add `"user_002": None` | `InvalidDataError` | ☐ |
| UT107 | New user with no login history | Keep both keys and set both lists to `[]` | Returns `None` without raising | ☐ |

Use one parameterised pytest function for UT93–UT106 and a separate success test for UT107. UT106 catches a premature return after the first profile. UT107 checks that empty lists are accepted even though missing fields are rejected. Tick each row once the corresponding test is in the project and passes.

### 5.9 — Blocked IP validation and normalisation

For UT108–UT120, pass the Python input directly to `validate_blocked_ips()` in `tests/test_validation.py`. UT109 checks the validator directly, while UT90 checks the same error through the file loader.

| ID | Scenario | Python input | Expected result | Done |
|---|---|---|---|:---:|
| UT108 | Root is a list | `[]` | `InvalidDataError` | ☐ |
| UT109 | Missing blocklist key | `{}` | `InvalidDataError` | ☐ |
| UT110 | Null blocklist | `{"blocked_ips": None}` | `InvalidDataError` | ☐ |
| UT111 | String instead of a list | `{"blocked_ips": "192.0.2.50"}` | `InvalidDataError` | ☐ |
| UT112 | Integer entry | `{"blocked_ips": [1]}` | `InvalidDataError` | ☐ |
| UT113 | Null entry | `{"blocked_ips": [None]}` | `InvalidDataError` | ☐ |
| UT114 | Empty IP string | `{"blocked_ips": [""]}` | `InvalidDataError` | ☐ |
| UT115 | Invalid IPv4 address | `{"blocked_ips": ["999.0.2.50"]}` | `InvalidDataError` | ☐ |
| UT116 | Invalid IPv6 address | `{"blocked_ips": ["2001:::1"]}` | `InvalidDataError` | ☐ |
| UT117 | Valid IPv4 address | `{"blocked_ips": ["192.0.2.50"]}` | `["192.0.2.50"]` | ☐ |
| UT118 | Valid IPv6 address | `{"blocked_ips": ["2001:0db8:0:0:0:0:0:1"]}` | `["2001:db8::1"]` | ☐ |
| UT119 | Mixed IPv4 and IPv6 | `{"blocked_ips": ["192.0.2.50", "2001:0DB8::1"]}` | `["192.0.2.50", "2001:db8::1"]` | ☐ |
| UT120 | Empty blocklist | `{"blocked_ips": []}` | `[]` | ☐ |
| UT121 | Equivalent IPv6 representations | Store `"2001:0db8:0:0:0:0:0:1"` and supply `"2001:db8::1"`, then reverse the pair | `check_ip()` returns `True` in both directions | ☐ |

Use `pytest.raises(InvalidDataError)` for UT108–UT116. Compare the full returned list with `==` for UT117–UT120. For UT121, pass the stored address through `validate_blocked_ips()`, then call `check_ip()` with the returned list and the incoming address. Leave the incoming address unchanged so the test exercises normalisation inside `check_ip()`.

## API test plan

Use FastAPI’s `TestClient(app)` in `tests/test_api.py`. Run the tests from the repository root with `python -m pytest tests/test_api.py -v`. No running Uvicorn server is required.

### Service endpoints

| ID | Request | HTTP | Expected JSON | Done |
|---|---|---|---|---|
| API01 | `GET /` | 200 | `service`, `version` and `description` match the application metadata | ☐ |
| API02 | `GET /health` | 200 | `{"status": "healthy"}` | ☐ |

### Login assessments

For API03–API20, send JSON to `POST /assess-login`. Start each case with a fresh copy of this request and apply only the indicated changes.

```json
{
    "user_id": "user_001",
    "device_id": "device_001",
    "country": "GB",
    "ip_address": "192.0.2.10",
    "recent_failed_attempts": 0
}
```

Use the `setup_data` fixture for API03–API05. Assert HTTP 200 and compare the complete JSON response, including `user_id` equal to `"user_001"`. A BLOCK decision still means the assessment completed successfully.

| ID | Change to request | Risk score | Risk level | Decision | Reasons | Done |
|---|---|---:|---|---|---|---|
| API03 | None | 0 | LOW | ALLOW | `[]` | ☐ |
| API04 | Set `recent_failed_attempts` to `5` | 40 | MEDIUM | MFA | `["Excessive recent failed attempts (5)"]` | ☐ |
| API05 | Set `ip_address` to `"192.0.2.50"` | 100 | HIGH | BLOCK | `["Blocked IP address"]` | ☐ |

### Exception handling

Use the temporary directories provided by `tests/conftest.py`. Leave the repository datasets unchanged. Check the status code and exact JSON body so that internal error details cannot slip into the response unnoticed.

| ID | Setup | HTTP | Expected JSON | Done |
|---|---|---|---|---|
| API06 | Use `setup_data` and set `user_id` to `"user_999"` | 404 | `{"detail": "User profile not found"}` | ☐ |
| API07 | Use `data_dir` alone and leave it empty | 503 | `{"detail": "Required data temporarily unavailable"}` | ☐ |
| API08 | Use `setup_data` and overwrite its temporary `user_profiles.json` with a single opening brace (`{`) | 500 | `{"detail": "Invalid internal dataset"}` | ☐ |

### Request validation

Parameterise API09–API16 with `pytest.mark.parametrize`. Assert HTTP 422 and check that an entry in `response.json()["detail"]` has the expected field in its `loc`, for example `["body", "ip_address"]`. For API17, compare the set of missing field names without relying on error order.

| ID | Invalid input | Expected field | Done |
|---|---|---|---|
| API09 | Integer `1` | `ip_address` | ☐ |
| API10 | Lowercase `"gb"` | `country` | ☐ |
| API11 | Negative integer `-1` | `recent_failed_attempts` | ☐ |
| API12 | JSON boolean `true` (Python `True`) | `recent_failed_attempts` | ☐ |
| API13 | Add unexpected field `"risk_score": 0` | `risk_score` | ☐ |
| API14 | Whitespace-only string `"   "` | `device_id` | ☐ |
| API15 | Empty string `""` | `user_id` | ☐ |
| API16 | Malformed address `"999.0.0.1"` | `ip_address` | ☐ |
| API17 | Replace the entire request with `{}` | All five required fields | ☐ |

### Application logging

In `tests/test_api.py`, use `valid_request` and `caplog` with the data fixture listed below. Before sending the request, call `caplog.set_level(logging.INFO, logger="uvicorn.error.loginsentinel")`. Filter `caplog.records` by that logger name and check that a single record contains both the expected severity and all listed message fragments.

| ID | Setup | HTTP | Log level | Expected message fragments | Done |
|---|---|---:|---|---|---|
| API18 | Use `setup_data` and set `ip_address` to `"192.0.2.50"` | 200 | INFO | `decision=BLOCK`, `risk_level=HIGH`, `risk_score=100` | ☐ |
| API19 | Use `setup_data` and set `user_id` to `"user_099"` | 404 | WARNING | `unknown user profile` | ☐ |
| API20 | Use `data_dir` alone, leave it empty and send the unchanged request | 503 | ERROR | `dataset unavailable` | ☐ |

**Privacy check for API18** — For every captured application record, verify that `record.getMessage()` excludes the submitted values of `user_id`, `device_id` and `ip_address`.
