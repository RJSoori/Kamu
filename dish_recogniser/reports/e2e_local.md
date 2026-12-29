# End-to-end check on local Supabase (2026-12-29)

`tests/e2e_local.py` signs in as a local demo owner, uploads the photo to their storage folder and calls the
`recognise-dish` Edge Function, which checks the login, ownership and daily limit first. Functions were run with
`supabase functions serve --env-file <file>`, with a different file per setup. Every call wrote one
`dish_predictions` row, and none of them holds a photo or a photo path.

| Case | Setup | Reply | Time |
|---|---|---|---|
| Food, model sure | model on | source `model`: "Pizza", Mains, catalogue description (confidence 0.9998) | 0.3 s |
| Not food, model sure | model on | source `model`, `not_food: true`, no suggestion (warning only) | 0.2 s |
| Unsure photo (ramen, model's top guess 33%) | model on | source `gemini`: "Corn Ramen", Mains; the model's top 3 (Panna Cotta, Ramen, Pork Chop) offered as buttons | 6.4 s |
| Model service stopped | model off, Gemini on | source `gemini`: "Pepperoni Pizza", Mains; a street photo came back `not_food: true` | 2.7-4.4 s |
| Gemini overloaded (it returned 503) | model off, Gemini on | source `none`, empty form | 4.4 s |
| Both services stopped | model off, no Gemini key | source `none`, empty form | 0.07 s |

Times are the whole Edge Function call on this laptop (`latency_ms` in the log).
Test photos came from the held-out test split, picked by their saved test-set scores.
