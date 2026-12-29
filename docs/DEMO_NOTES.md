# Kamu demo notes

## 1. What was built

- **Demo data and better search (Job 1).** The data is 500 fictional Sri Lankan restaurants with menus, reviews and facilities (pool table, parking, Wi-Fi…). Mood search ("somewhere quiet to work with Wi-Fi") now uses the facilities, and customers can filter on 10 of them. All of this is live.
- **Dish recogniser (Job 2).** A restaurant owner uploads a photo of a dish, and Kamu fills in the menu form with a name, category and short description. The owner checks it, adds the price and saves. Kamu never guesses the price, halal/vegan, allergies, spice level or portion size.
  - **Our model** runs first. It is small, free and fast.
  - **Gemini** is asked only when our model is unsure.
  - If both fail, the owner gets an empty form, so nothing breaks.
  - Non-food photos get a warning.
  - Every suggestion is logged, together with the name the owner finally saved, so we can see how often it was right.

## 2. Real results

**Search (50 test searches, local copy of the data):**

| | Found a right place in top 5 | Top 5 that were right | MRR |
|---|---|---|---|
| Vibe only | 100% | 80% | 0.90 |
| Vibe + facilities | 98% | 80% | 0.91 |
| + filters | 98% | **85%** | **0.95** |

The filters help. The facilities sentence made no measurable difference here, because the demo descriptions already mention facilities. One search failed: "romantic dinner for our anniversary".

**Our model (25,340 test photos it never saw, tested once):**

- First guess right: **80.0%**. Right answer in its top 3: **92.0%**. Macro F1: **0.80**.
- When it is sure (74% of photos), it is right **92.5%** of the time. The other photos go to Gemini.
- It recognises non-food photos 95.6% of the time, and it never called a food photo "not food".
- Its weakest dishes are steak, filet mignon and pork chop, because they look alike.

**Against Gemini (the same 100 photos):**

| | Ours | Gemini | Both, as Kamu uses them |
|---|---|---|---|
| Correct | 83% | **96%** | **93%** |
| Time per photo | **0.11 s** | 2.9 s | Gemini only for 25 of 100 |
| Cost per 1,000 photos | **$0** | $0.50 (paid tier) | about $0.13 |

Gemini is more accurate on its own. Using both keeps most of Gemini's accuracy, and three-quarters of the photos get an instant, free answer. Gemini may have seen these public photos during its training. Our model never saw the test photos.

## 3. How the model works

- **EfficientNet-B0** is a small image model (16.5 MB) that Google trained on ImageNet, a collection of over a million everyday photos. It already "sees" shapes, textures and colours, like a cook who knows ingredients but not your menu.
- **Transfer learning:** we kept everything it had learned and only trained a new last layer that picks between our 101 dishes plus "not food". That is fast and needs little data.
- **Fine-tuning:** we then also let the last 3 blocks of the model adjust slightly, with a small learning rate. This raised the validation score from 0.66 to 0.75.
  - Training data: 500 photos per dish from Food-101, plus 600 photos of rooms and streets from Places365 for "not food".
- **Confidence:** the model gives every dish a score, and the scores add up to 100%. We adjusted the scores so that "70% sure" really means right about 70% of the time (this is called temperature scaling). On a separate set of photos, scores above **58%** were right 90% of the time, so 58% is the cut-off. Below that, Kamu asks Gemini.
- **Top-3:** the three dishes with the highest scores. When the model is unsure, the owner sees them as buttons, and one tap fills the form.
- **F1** combines two things: how often the model is right when it says "pizza", and how many of the pizzas it finds. **Macro F1** averages this over all dishes, so a weak dish can't hide behind a strong one.

## 4. Five-minute demo

Before you start, make sure Docker Desktop is running. Then run `python demo.py` in the repo folder and wait for "Ready". Photos are in `dish_recogniser/data/demo_photos/`.

1. **(0:30) The problem.** Owners type every menu item by hand. Open http://localhost:3001 and sign in as `demo.owner@kamu.local` / `demo-owner-password`. Open the restaurant's menu and scroll to **"Add an item"**. Not "Add dishes from a photo": that is the menu import, a different feature.
2. **(1:00) Sure photo.** Upload `food_sure.jpg`. "Pizza" appears in about 0.3 s, with "AI suggestion" badges. Point out that the price says "Please add": the AI never guesses the price. Add a price and click "Add to menu".
3. **(1:00) Unsure photo.** Upload `unsure.jpg` (ramen). Our model isn't sure, so Gemini answers ("Corn Ramen") in about 2–6 s, and the top-3 buttons appear. Tap one to show how it fills the form.
4. **(0:30) Not food.** Upload `not_food.jpg`. A warning appears.
5. **(0:30) Your own photo.** Upload a phone photo of a real dish. A Sri Lankan dish like kottu isn't one of the 101 dishes, so expect Gemini to answer.
6. **(0:30) Safety.** If the model service is down, Gemini answers. If both are down, the owner gets an empty form. Owners are limited to 40 recognitions a day.
7. **(1:00) Results.** Show the table in section 2: 80% on its own, 93% together with Gemini, with Gemini needed for only a quarter of photos.

## 5. Likely interview questions

1. **Why not just use Gemini?** It is more accurate (96% vs 83%), but it is slower, costs money at scale and needs the internet. Together they get 93% with a quarter of the calls.
2. **Why EfficientNet-B0?** It is small and fast on a normal CPU (0.11 s), and it is accurate for its size. It trained on a 4 GB laptop GPU.
3. **Transfer learning vs fine-tuning?** Transfer learning trains only the new last layer. Fine-tuning also adjusts some earlier layers a little. We did both, in that order.
4. **How did you avoid cheating on the test?** The test photos were kept apart, and near-duplicate photos were removed from training. The test was run once, and a lock file stops it from being run again by accident.
5. **Why macro F1 and not accuracy?** Accuracy can look good while a few dishes fail. Macro F1 treats every dish equally.
6. **How was the 58% cut-off chosen?** It is the lowest score where accepted answers were at least 90% right on the validation photos, never on the test photos.
7. **Why is test accuracy higher than validation?** Food-101's training photos have some wrong labels on purpose, and its test photos were cleaned.
8. **What if the photo is not food?** It is one of the classes ("not food"). The model catches 95.6% of them, and the owner sees a warning.
9. **How is it secured?** Owners must be signed in and can only use photos of their own restaurant. There is a daily limit, and the model service needs a secret key. Gemini's reply is filtered so it can't add prices, dietary claims or marketing words.
10. **What would you improve?** Add Sri Lankan dishes, using photos owners have approved. Learn from the logged corrections. Tell apart look-alike dishes (steak vs filet mignon).
