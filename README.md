# Still wet

> **A robot finishes walls fast. Why does the floor still take a week?** Because the walls have to dry. On six rooms, one dehumidifier in the slowest room saves as much time as a robot twice as fast.

Three coats of joint compound, sanding, primer: a wall is finished in steps, and each coat must be dry before the next one. So what finishes a floor sooner, a faster robot or a drier room?

**[Finish a floor](https://harshpaswanpro.github.io/still-wet/)**

[![Six rooms on the 20th floor of an unfinished tower. Some joints are still grey and wet](assets/floor.jpg)](https://harshpaswanpro.github.io/still-wet/)

**Play one week.** Look at the humidity, choose the order of six rooms, and place your only dehumidifier. Then watch the joints turn from grey to white while days and nights go by.

## Why I made it

In October 2026 I read about [a company that builds robots for wall finishing](https://thedeeptech.in/article/india-founded-origin-comes-out-of-stealth-with-20-million-to-put-wall-finishing-robots-on-construction-sites). A faster machine is the obvious gain. As a chemical engineering student I wondered about the part that no machine can hurry: water leaving a wall. I do not know how that company plans its work.

## What it found

Six rooms, one robot, average of 400 simulated floors:

| How the week is planned | Days until the last room is primed | Coats spoiled | Hours the robot waits in its shift |
|---|---|---|---|
| Wait 24 hours after every coat | 8.2 | 1.2 | 32 |
| Check the wall and go where it is dry | 6.2 | 0 | 14 |
| The same, with a robot twice as fast | 5.7 | 0 | 25 |
| The same, with one dehumidifier and damp rooms first | 5.6 | 0 | 8 |

- **Checking the wall is the biggest gain, and it costs almost nothing.** In damp rooms 24 hours are too short, in dry rooms too long.
- **The dehumidifier belongs in the room that dries slowest.** That is not always the most humid one, because a cold room dries slowly too.
- **It depends on the size of the job.** With 20 rooms there is always a dry wall somewhere. Then the faster robot saves 6 days and the dehumidifier less than one.

![Days until a floor is ready, for 4 to 20 rooms](assets/days.png)

## How it works

- The drying times are real. They come from the [table of a joint compound maker](https://pdf.lowes.com/productdocuments/d4bee84a-0263-4446-b7f5-9f839cee5a19/74617880.pdf): 17 hours for a full coat at 70 °F and 50% humidity, 72 hours at 90%. The [Gypsum Association](https://www.gypsum.org/wp-content/uploads/2011/11/GA-236-13.pdf) says that the time changes in proportion to the thickness of the coat.
- `src/wetwall/model.py` reads between the lines of that table and lets one robot work from 7 am to 5 pm. Walls also dry at night.
- A coat that goes on a wall that is not dry is taken off and done again.
- `web/` runs the same model in the browser. A test checks that it matches Python.

```
pip install -e ".[dev]"
python -m wetwall     # writes reports/, assets/days.png and web/data.json
pytest -q
npm install && npm run build
```

## Limits

Only the drying table is real. The rooms, their air, the speed of the robot (40 m² an hour) and the 22 points of humidity that a dehumidifier removes are my guesses (`config.yml`). The air stays the same all week, wet walls do not make it more humid, and there is only one robot. A first real check would be cheap: put a humidity logger in six rooms, note when each coat is really dry, and compare that with the table.

A practice project by Harsh Paswan. Not connected to any company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
