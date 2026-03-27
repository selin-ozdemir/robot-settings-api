# Robot Settings Assistant — Demo

A natural language demo of the Robot Settings API powered by Claude.
Six queries are run in a shared conversation so Claude remembers context across turns.

---

## Setup

**Terminal 1 — start the API:**
```
uvicorn main:app --reload
```

**Terminal 2 — run the demo:**
```
set ANTHROPIC_API_KEY=sk-ant-...
python demo.py
```

---

## Seeded Robots

| Name  | Model     | ID                                   |
|-------|-----------|--------------------------------------|
| Alpha | R2-Series | 788cb211-ece9-42d0-8679-7e541f35e487 |
| Beta  | X1-Pro    | 4c428ebf-6ed5-4a46-a3a7-f29ade50dae1 |
| Gamma | X1-Pro    | d5c32a2a-2071-469a-8e4c-89249ee9a919 |

---

## Query 1 — Show me all the robots we have.

**Tool call:**
```
>> Calling list_robots({})
<< {"total":3,"robots":[{"id":"788cb211-...","name":"Alpha","model":"R2-Series",...},
                         {"id":"4c428ebf-...","name":"Beta","model":"X1-Pro",...},
                         {"id":"d5c32a2a-...","name":"Gamma","model":"X1-Pro",...}]}
```

**Assistant:**
Here are all **3 robots** currently registered:

| # | Name  | Model     | ID           | Created      |
|---|-------|-----------|--------------|--------------|
| 1 | Alpha | R2-Series | `788cb211-…` | Mar 27, 2026 |
| 2 | Beta  | X1-Pro    | `4c428ebf-…` | Mar 27, 2026 |
| 3 | Gamma | X1-Pro    | `d5c32a2a-…` | Mar 27, 2026 |

---

## Query 2 — What are the current settings for Alpha?

**Tool call:**
```
>> Calling get_settings({"robot_id":"788cb211-ece9-42d0-8679-7e541f35e487"})
<< {"robot_id":"788cb211-...","speed":50.0,"mode":"idle","language":"en-US",
    "volume":70,"brightness":80,"sleep_timeout":300,"wifi_enabled":true,...}
```

**Assistant:**
Here are **Alpha's** current settings:

| Setting       | Value              |
|---------------|--------------------|
| Speed         | 50                 |
| Mode          | Idle               |
| Language      | en-US              |
| Volume        | 70                 |
| Brightness    | 80                 |
| Sleep Timeout | 300 seconds (5 min)|
| Wi-Fi         | Enabled            |

---

## Query 3 — Turn off wifi for Alpha and set its speed to 90.

**Tool call:**
```
>> Calling update_settings({"robot_id":"788cb211-...","settings":{"wifi_enabled":false,"speed":90}})
<< {"robot_id":"788cb211-...","speed":90.0,"mode":"idle","language":"en-US",
    "volume":70,"brightness":80,"sleep_timeout":300,"wifi_enabled":false,...}
```

**Assistant:**
Done! **Alpha** has been updated:

- **Wi-Fi** → Disabled
- **Speed** → 90

All other settings remain unchanged.

---

## Query 4 — Put Beta and Gamma into autonomous mode and set their volume to 30.

**Tool call:**
```
>> Calling bulk_update_settings({"robot_ids":["4c428ebf-...","d5c32a2a-..."],
                                  "settings":{"mode":"autonomous","volume":30}})
<< {"succeeded":["4c428ebf-...","d5c32a2a-..."],"failed":[],"updated_count":2}
```

**Assistant:**
Done! Both **Beta** and **Gamma** have been updated:

- **Mode** → Autonomous
- **Volume** → 30

All other settings remain unchanged.

---

## Query 5 — Reset Gamma back to its default settings.

**Tool call:**
```
>> Calling reset_settings({"robot_id":"d5c32a2a-2071-469a-8e4c-89249ee9a919"})
<< {"robot_id":"d5c32a2a-...","speed":50.0,"mode":"idle","language":"en-US",
    "volume":70,"brightness":80,"sleep_timeout":300,"wifi_enabled":true,...}
```

**Assistant:**
**Gamma** has been reset to factory defaults:

| Setting       | Value              |
|---------------|--------------------|
| Speed         | 50                 |
| Mode          | Idle               |
| Language      | en-US              |
| Volume        | 70                 |
| Brightness    | 80                 |
| Sleep Timeout | 300 seconds (5 min)|
| Wi-Fi         | Enabled            |

---

## Query 6 — Give me a summary of the settings for all three robots.

**Tool calls:**
```
>> Calling get_settings({"robot_id":"788cb211-..."})
<< {"speed":90.0,"mode":"idle","volume":70,"wifi_enabled":false,...}

>> Calling get_settings({"robot_id":"4c428ebf-..."})
<< {"speed":50.0,"mode":"autonomous","volume":30,"wifi_enabled":true,...}

>> Calling get_settings({"robot_id":"d5c32a2a-..."})
<< {"speed":50.0,"mode":"idle","volume":70,"wifi_enabled":true,...}
```

**Assistant:**
Here's a side-by-side summary of all three robots:

| Setting       | Alpha      | Beta       | Gamma      |
|---------------|------------|------------|------------|
| Speed         | 90         | 50         | 50         |
| Mode          | Idle       | Autonomous | Idle       |
| Language      | en-US      | en-US      | en-US      |
| Volume        | 70         | 30         | 70         |
| Brightness    | 80         | 80         | 80         |
| Sleep Timeout | 300s       | 300s       | 300s       |
| Wi-Fi         | Disabled   | Enabled    | Enabled    |

Notable differences from defaults:
- **Alpha** — Speed boosted to 90, Wi-Fi turned off
- **Beta** — Mode set to Autonomous, Volume lowered to 30
- **Gamma** — All defaults (just reset)

---

## What to observe

| # | Highlight |
|---|-----------|
| 1 | Claude resolved robot **names to IDs** automatically using context from Query 1 |
| 2 | Single-robot update used `PATCH /robots/{id}/settings` |
| 3 | Multi-robot update used `PATCH /settings/bulk` — one API call for two robots |
| 4 | Conversation is **stateful** — Query 6 reflects all changes made in queries 3–5 |
| 5 | Query 6 fetched all three robots in parallel before composing the summary table |
