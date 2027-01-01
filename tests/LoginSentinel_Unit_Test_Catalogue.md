# LoginSentinel test catalogue

The counts below describe pytest cases after parametrisation. A scenario can check several fields, and one function can exercise multiple cases. Keep execution results with the Jenkins build that produced them.

| Suite | Cases | Purpose |
|---|---:|---|
| [Unit](test_unit.py) | 101 | Rules, thresholds and file loaders |
| [Integration](test_integration.py) | 12 | Complete assessments against temporary JSON files |
| [Validation](test_validation.py) | 31 | Profile structure, IP normalisation and duplicate keys |
| [API](test_api.py) | 20 | HTTP contracts, validation, privacy and log severity |
| **Total** | **164** | |

## Unit tests

| Function | Cases | Expected behaviour |
|---|---:|---|
| check_device | 3 | Recognised device passes. Unknown device and empty history return False. |
| check_country | 3 | Recognised country passes. Unknown country and empty history return False. |
| check_ip | 5 | Match and miss for each IP family, plus an empty blocklist. |
| check_failed_attempts | 6 | Return 0, 2, 4, 5 or 100 unchanged. A missing dictionary key raises KeyError. |
| get_user_profile | 4 | Retrieve each known profile. An absent user or empty mapping raises UserNotFoundError. |
| calculate_risk_score | 56 | Eight boundaries and 48 combinations, including reasons. |
| risk_assessment | 15 | Thirteen valid scores and two out-of-range values. |
| load_user_profiles | 4 | Multiple profiles, empty mapping, missing file and malformed JSON. |
| load_blocked_ips | 5 | Extract the address list, accept an empty list, reject missing file, malformed JSON and missing key. |

Missing files raise DataUnavailableError. Malformed JSON and a missing blocklist key raise InvalidDataError.

### Scoring and decisions

With a known device, known country and unlisted IP, attempts 0, 1 and 2 score 0. Attempts 3 and 4 score 20. Attempts 5, 6 and 100 score 40.

The matrix uses six attempt counts (0–5) × two device states × two country states × two IP states. Each unrecognised device or country adds 25. A blocked IP sets the score to 100. The test compares sorted reason lists so losing a reason fails the test even when the score is correct.

| Scores tested | Level | Decision |
|---|---|---|
| 0, 1, 28, 29 | LOW | ALLOW |
| 30, 31, 58, 59 | MEDIUM | MFA |
| 60, 61, 90, 99, 100 | HIGH | BLOCK |
| −1, 101 | ValueError | No decision |

## Integration tests

The setup_data fixture writes synthetic profiles and a blocklist under tmp_path. IT01–08 verify user ID, score, level, decision and reasons together.

| Case | Change from normal login | Expected result |
|---|---|---|
| IT01 | None | 0 LOW ALLOW, no reasons |
| IT02 | New device | 25 LOW ALLOW |
| IT03 | New country | 25 LOW ALLOW |
| IT04 | Both new | 50 MEDIUM MFA |
| IT05 | Five failures | 40 MEDIUM MFA |
| IT06 | Five failures and new device | 65 HIGH BLOCK |
| IT07 | Blocklisted IP | 100 HIGH BLOCK |
| IT08 | Blocklisted IP and all other risks | 100 HIGH BLOCK, four reasons |
| IT09 | Unknown user | UserNotFoundError |
| IT10a | Remove user_profiles.json | DataUnavailableError |
| IT10b | Remove blocked_ips.json | DataUnavailableError |
| IT11 | Incomplete JSON in user_profiles.json | InvalidDataError |

## Dataset validation

UT93–107 contribute 15 cases. UT108–121 contribute 15 because UT121 runs twice. UT122 adds one loader regression.

Start each case with a fresh valid profile and change only the value described in the table.

```python
profiles = {
    "user_001": {
        "known_devices": ["device_001"],
        "known_countries": ["GB"]
    }
}
```

| ID | Scenario | Change to input | Expected result |
|---|---|---|---|
| UT93 | Root is a list | Replace the entire input with `[]` | `InvalidDataError` |
| UT94 | Empty user ID | Replace the user key with `""` | `InvalidDataError` |
| UT95 | Whitespace-only user ID | Replace the user key with `"   "` | `InvalidDataError` |
| UT96 | Null profile | Set the value of `user_001` to `None` | `InvalidDataError` |
| UT97 | Missing devices | Remove `known_devices` | `InvalidDataError` |
| UT98 | Missing countries | Remove `known_countries` | `InvalidDataError` |
| UT99 | Devices supplied as a string | Set `known_devices` to `"device_001"` | `InvalidDataError` |
| UT100 | Numeric device ID | Set `known_devices` to `[1]` | `InvalidDataError` |
| UT101 | Empty device ID | Set `known_devices` to `[""]` | `InvalidDataError` |
| UT102 | Countries supplied as a string | Set `known_countries` to `"GB"` | `InvalidDataError` |
| UT103 | Three-letter code | Set `known_countries` to `["GBR"]` | `InvalidDataError` |
| UT104 | Lowercase code | Set `known_countries` to `["gb"]` | `InvalidDataError` |
| UT105 | Numeric country code | Set `known_countries` to `[1]` | `InvalidDataError` |
| UT106 | Invalid second profile | Keep the first profile valid and add `"user_002": None` | `InvalidDataError` |
| UT107 | New user with no login history | Keep both keys and set both lists to `[]` | Returns `None` without raising |

UT106 catches a premature return after the first profile. UT107 checks that empty lists are accepted even though missing fields are rejected.

### Blocked IP validation and normalisation

For UT108–UT120, pass the Python input directly to `validate_blocked_ips()` in `tests/test_validation.py`. UT109 checks the validator directly, while test_load_blocked_ips_missing_key checks the same error through the file loader.

| ID | Scenario | Python input | Expected result |
|---|---|---|---|
| UT108 | Root is a list | `[]` | `InvalidDataError` |
| UT109 | Missing blocklist key | `{}` | `InvalidDataError` |
| UT110 | Null blocklist | `{"blocked_ips": None}` | `InvalidDataError` |
| UT111 | String instead of a list | `{"blocked_ips": "192.0.2.50"}` | `InvalidDataError` |
| UT112 | Integer entry | `{"blocked_ips": [1]}` | `InvalidDataError` |
| UT113 | Null entry | `{"blocked_ips": [None]}` | `InvalidDataError` |
| UT114 | Empty IP string | `{"blocked_ips": [""]}` | `InvalidDataError` |
| UT115 | Invalid IPv4 address | `{"blocked_ips": ["999.0.2.50"]}` | `InvalidDataError` |
| UT116 | Invalid IPv6 address | `{"blocked_ips": ["2001:::1"]}` | `InvalidDataError` |
| UT117 | Valid IPv4 address | `{"blocked_ips": ["192.0.2.50"]}` | `["192.0.2.50"]` |
| UT118 | Valid IPv6 address | `{"blocked_ips": ["2001:0db8:0:0:0:0:0:1"]}` | `["2001:db8::1"]` |
| UT119 | Mixed IPv4 and IPv6 | `{"blocked_ips": ["192.0.2.50", "2001:0DB8::1"]}` | `["192.0.2.50", "2001:db8::1"]` |
| UT120 | Empty blocklist | `{"blocked_ips": []}` | `[]` |
| UT121 | Equivalent IPv6 representations | Store `"2001:0db8:0000:0000:0000:0000:0000:0001"` and supply `"2001:db8::1"`, then reverse the pair | `check_ip()` returns `True` in both directions |

**UT122 · Duplicate user IDs.** Write two raw JSON entries for user_001 with different devices. Expect load_user_profiles() to raise InvalidDataError. A Python dictionary would discard the duplicate before the loader saw it.

## API tests

FastAPI TestClient exercises the application in process. These cases do not require a running container.

| Case | Request or condition | Expected result |
|---|---|---|
| API01–02 | GET / and GET /health | 200 with service metadata and healthy status respectively |
| API03–05 | Normal, five failures, blocked IP | 200 with complete ALLOW, MFA and BLOCK responses respectively |
| API06 | Unknown user | 404 User profile not found |
| API07 | Missing datasets | 503 Required data temporarily unavailable |
| API08 | Malformed profiles | 500 Invalid internal dataset |
| API09–16 | Numeric IP, lowercase country, negative attempts, Boolean attempts, extra risk_score, blank device, empty user, invalid IPv4 | 422 identifying the offending field |
| API17 | Empty object | 422 identifying all five missing fields |
| API18 | Blocklisted IP | 200 and INFO with BLOCK, HIGH and 100. Application messages omit submitted user ID, device ID and IP. |
| API19 | Unknown user | 404 and WARNING containing `user profile not found` |
| API20 | Missing datasets | 503 and ERROR containing `dataset unavailable` |

## Reproduce from the repository root

```powershell
python -m pytest --collect-only -q
python -m pytest --cov=src --cov-branch --cov-report=term-missing --cov-fail-under=95 --cov-precision=2
```
