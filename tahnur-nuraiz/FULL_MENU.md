# Tahnur Nuraiz — Full Menu (real printed menu)

Source: the real 14-page printed menu the owner sent on 2026-12-07 (cover + order-info page + 12 menu pages). Transcribed item by item from the photos. Prices in TK exactly as printed. This menu is authoritative and replaces the old 12-dish menu used by the bot, Mini App and website.

Total: **235 items** in **16 categories**. Machine-readable copy: `full_menu.json`. Order info: available on Foodpanda, Foodi and Pathao, Facebook, WhatsApp +8801989999898, ORDER NOW. Restaurant is temporarily closed since 6 Dec 2026 — test/demo orders only.

## Conflicts with the old 12-dish menu — read first

The old menu (bot / Mini App / website, built from app.py) had 12 dishes. The new printed menu does NOT contain most of them under the same name or price. The new printed-menu prices below are authoritative — the old prices were NOT kept. Nothing was silently changed; every old item is listed here:

| Old item (old price) | What the real menu says now |
|---|---|
| Kacchi Biryani — 320 TK | No plain "Kacchi Biryani". Closest: Cow Meats Half Kacchi — 250 TK; Goat Meats Half Kacchi — 270 TK (Heavy Food). Full-size Kacchi is not listed at all. |
| Chicken Biryani — 250 TK | No plain "Chicken Biryani". Closest: Farm Chicken Biryani — 140 TK; Local/Shonali Chicken Biryani — 180 TK (Heavy Food). |
| Beef Tehari — 280 TK | No plain "Beef Tehari". Closest: Cow Meats Half Tehari — 200 TK; Goat Meats Half Tehari — 230 TK (Heavy Food). |
| Ilish Bhuna + Bhat — 450 TK | Not listed. Closest fish items: Mustard Hilsa — 220 TK; Sweet Yogurt Hilsa — 230 TK; Spicy Hilsa Curry (Bhuna/Jhol) — 230 TK; Hilsa Piece Fried — 140 TK (Fish Item). No "+ Bhat" combos are listed anywhere. |
| Rui Mach Bhuna + Bhat — 220 TK | Not listed as a combo. Closest: Rui Fish Curry (Bhuna/Jhol) — 150 TK; Rui Fish Piece Fried — 120 TK (Fish Item); Rui Fish Mashed — 80 TK (Mashed Item). |
| Shorshe Ilish — 480 TK | Not listed under that name. Closest: Mustard Hilsa — 220 TK (Fish Item). |
| Chicken Curry + Bhat — 200 TK | Not listed as a combo. Closest: Chicken Bhuna — 150 TK; Chicken Thin Curry — 140 TK (Meat & Chicken). |
| Beef Bhuna + Bhat — 260 TK | Not listed as a combo. Closest: Cow Meat Bhuna — 220 TK (Meat & Chicken). |
| Dal Bhat + Dim Bhuna — 150 TK | Not listed as a combo. Closest separate items: Thin Lentil — 45 TK / Thick Lentil — 70 TK (Lentils); Farm Egg Curry (Bhuna) — 65 TK (Egg Item). |
| Khichuri + Beef — 230 TK | Not listed as a combo. Closest: Plain Khichuri — 100 TK (Rice & Bread); Cow Meat Bhuna — 220 TK (Meat & Chicken); Cow Meats (1Ps) Half Khichuri — 200 TK (Heavy Food). |
| Paratha + Beef Bhuna — 180 TK | Not listed as a combo. Closest separate items: Paratha — 40 TK (Rice & Bread); Cow Meat Bhuna — 220 TK (Meat & Chicken). |
| Firni + Borhani — 120 TK | Not listed at all — no Firni and no Borhani anywhere in the printed menu. Desserts are: Bundia 100, Cup Cake 130, Milk Lachha Shemai 130, Egg Pudding 150, Milk Lachha Special Shemai 160, Milk & Aromatic Rice Pudding (Payesh) 170 TK. |

Other notes:
- The printed menu prices are mostly per single item/plate as written; several items are "Half" portions (e.g. all Heavy Food items are Half). There is no full-size Kacchi/Biryani/Tehari price on the menu.
- Two items have two sizes in one line: Water (500ML/1Litre) — 19/39 TK and Mojo (500ML/1Litre) — 29/59 TK. In `full_menu.json` the price is the first (smaller) price (19 / 29) and `price_text` keeps the full "19/39 TK" / "29/59 TK". The bot and Mini App charge the smaller price for these two.
- Some items cost less than the 150 TK minimum order (e.g. Tea 15 TK, One Time Fork & Spoon 5 TK) — the 150 TK minimum order rule still applies to the whole order, not to a single item.
- Spelling is kept as printed, including: "Boil Flour Breed" (Rice & Bread), "Cow's Meat Pitha Pitha", "Teasle Gourd Stir-fry", "Lacchi", "Leyar / kok Murgi Bhuna", "MashKalai Dal with Rui Fish Head", "Ilish Fish Mashed (Vorta)".
- Billing rules are unchanged: 15% discount on subtotal 600+, delivery 40 TK, free delivery when subtotal minus discount is 1000+, minimum order 150 TK.

## Items by category

### Heavy Food (20 items)

- Egg Khichuri (Half) — 90 TK
- Egg Omelet Khichuri (Half) — 100 TK
- Farm Chicken (Leg Piece) Khichuri(Half) — 140 TK
- Local Chicken Half Khichuri — 180 TK
- Shonali Chicken (Leg Piece) Half Khichuri — 180 TK
- Duck Meats (1Ps) Half Khichuri — 200 TK
- Cow Meats (1Ps) Half Khichuri — 200 TK
- Goat Meats (1Ps) Half Khichuri — 200 TK
- Egg Polao (Half) — 100 TK
- Farm Chicken Half Polao — 150 TK
- Local Chicken Half Polao — 180 TK
- Shonali Chicken Half Polao — 180 TK
- Half Polao With (1Ps) Cow Meats Bhuna — 200 TK
- Half Polao With (1Ps) Goat Meats Bhuna — 230 TK
- Farm Chicken Biryani — 140 TK
- Local/Shonali Chicken Biryani — 180 TK
- Cow Meats Half Tehari — 200 TK
- Goat Meats Half Tehari — 230 TK
- Cow Meats Half Kacchi — 250 TK
- Goat Meats Half Kacchi — 270 TK

### Meat & Chicken (24 items)

- Chicken Bhuna — 150 TK
- Chicken Thin Curry — 140 TK
- Lentil Chicken — 150 TK
- Chicken Spicy Gravy — 150 TK
- Chicken Chili Onion — 160 TK
- Chicken Masala — 160 TK
- Sweet Chicken — 160 TK
- Achari Chicken — 170 TK
- Chicken Vegetable — 180 TK
- Leyar / kok Murgi Bhuna — 180 TK
- Shonali Chicken Bhuna — 210 TK
- Local Chickens Bhuna — 250 TK
- Local Chickens Potato Curry — 250 TK
- Duck Bhuna — 240 TK
- Cow Meat Spicy Curry — 220 TK
- Cow Meat & Potato Curry — 230 TK
- Cow Meat Bhuna — 220 TK
- Cow Meat Sweet Gravy — 230 TK
- Cow Solid Liver and Potato Curry — 220 TK
- Gorur Bot Bhuna — 180 TK
- Goat Meat Spicy Curry — 250 TK
- Goat Meat & Potato Gravy — 250 TK
- Goat Meat Bhuna — 250 TK
- Chagoler Bot Bhuna — 165 TK

### Fish Item (23 items)

- Pabda Fish Piece Fried — 70 TK
- Pangash Fish Piece Fried — 80 TK
- Koi Fish Piece Fried — 120 TK
- Pangash Fish Curry (Bhuna/Jhol) — 120 TK
- Rui Fish Piece Fried — 120 TK
- Koi Fish Curry (Bhuna/Jhol) — 150 TK
- Pabda Fish Curry (Bhuna/Jhol) — 120 TK
- Shing Fish Curry (Bhuna/Jhol) — 130 TK
- Taki Fish Curry (Bhuna/Jhol) — 130 TK
- Rui Fish Curry (Bhuna/Jhol) — 150 TK
- Hilsa Piece Fried — 140 TK
- Prawn Piece Fried — 140 TK
- Mustard Hilsa — 220 TK
- Sweet Yogurt Hilsa — 230 TK
- Spicy Hilsa Curry (Bhuna/Jhol) — 230 TK
- Prawn Curry (Bhuna) — 220 TK
- Rupchada Fish Piece Fried — 350 TK
- Kachki Fish Bhuna — 100 TK
- Chapila Fish Bhuna — 100 TK
- Telapiya Fish Fried — 90 TK
- Telapiya Fish Bhuna — 120 TK
- Tengra Fish Bhuna — 140 TK
- MashKalai Dal with Rui Fish Head — 120 TK

### Egg Item (15 items)

- Farm Egg Boiled — 35 TK
- Farm Egg Fried — 40 TK
- Farm Egg Poached — 40 TK
- Farm Egg Scrambled — 40 TK
- Farm Egg Curry (Bhuna) — 65 TK
- Duck Egg Boiled — 45 TK
- Duck Egg Fried — 50 TK
- Duck Egg Poached — 50 TK
- Duck Egg Scrambled — 50 TK
- Duck Egg Curry (Bhuna) — 80 TK
- Local Chicken Egg Boiled — 50 TK
- Local Chicken Egg Fried — 50 TK
- Local Chicken Egg Poached — 50 TK
- Local Chicken Egg Scrambled — 50 TK
- Local Chicken Egg Curry (Bhuna) — 80 TK

### Mashed Item (21 items)

- Mashed Chili — 45 TK
- Mashed Potato — 65 TK
- Mashed Egg — 65 TK
- Mashed Garlic — 65 TK
- Mashed Lentil — 65 TK
- Mashed Potato & Egg — 65 TK
- Mashed Bitter Gourd — 65 TK
- Mashed Green Banana — 65 TK
- Mashed Eggplant — 65 TK
- Mashed Tomato — 65 TK
- Mashed Black Cumin — 65 TK
- Mashed Eggplant & Tomato — 65 TK
- Mashed Beans — 65 TK
- Mashed Okra — 65 TK
- Mashed Dry Loitta Fish — 120 TK
- Mashed Dry Chepa Fish — 120 TK
- Mashed Dry Chingri Fish — 120 TK
- Rui Fish Mashed — 80 TK
- Pangash Fish Mashed — 80 TK
- Chingri Fish Mashed — 80 TK
- Ilish Fish Mashed (Vorta) — 120 TK

### Fried & Stir-Fry (23 items)

- Eggplant Fried — 40 TK
- Wax Gourd Fried — 40 TK
- Pointed Gourd Fried — 70 TK
- Eggplant Stir-fry — 70 TK
- Eggplant Stir-fry with Choto Chingri — 100 TK
- Radish Stir-fry — 70 TK
- Okra Stir-fry — 70 TK
- Cauliflower Stir-fry — 70 TK
- Turnip Stir-fry — 70 TK
- Potato Stir-fry — 70 TK
- Potato & Papaya Stir-fry — 70 TK
- Potato & Bitter Gourd Stir-fry — 70 TK
- Bitter Gourd Stir-fry — 70 TK
- Sweet Pumpkin Stir-fry — 70 TK
- Sweet Pumpkin Stir-fry with Choto Chingri — 100 TK
- Pointed Gourd Stir-fry — 70 TK
- Beans Stir-fry — 70 TK
- Cabbage Stir-fry — 70 TK
- Cabbage Stir-fry with Choto Chingri — 100 TK
- Potato & Yardlong Bean Stir-fry — 70 TK
- Egg & Snake Gourd Stir-fry — 70 TK
- Mixed Vegetable Stir-fry — 70 TK
- Teasle Gourd Stir-fry — 70 TK

### Curry (7 items)

- Cauliflower & Egg Curry — 80 TK
- Potato & Egg Curry — 80 TK
- Bottle Gourd & Prawn Curry — 120 TK
- Bottle Gourd & Hilsa Curry — 230 TK
- Mixed Vegetable Curry — 90 TK
- Cauliflower & Chicken Curry — 180 TK
- Vegetable & Hilsa Curry — 240 TK

### Shak/Parsley (10 items)

- Bottle Gourd Flower Fry — 30 TK
- Sweet Pumpkin Flower Fry — 30 TK
- Lal Shak — 70 TK
- Boitta Shak — 70 TK
- Kolmi Shak — 70 TK
- Mula Shak — 70 TK
- Shorisha Shak — 70 TK
- Palong Shak — 80 TK
- Data Shak — 80 TK
- Lau Patar Shak — 70 TK

### Rice & Bread (11 items)

- White Rice (Half) — 30 TK
- White Rice (Full) — 50 TK
- Panta Bhat (Water Rice) — 40 TK
- Coarse Grain Rice — 50 TK
- Vaja Bhat — 50 TK
- Plain Khichuri — 100 TK
- Plain Polao — 100 TK
- Egg Fried Rice — 100 TK
- Egg & Chicken Fried Rice — 150 TK
- Boil Flour Breed — 30 TK
- Paratha — 40 TK

### Lentils (5 items)

- Thin Lentil — 45 TK
- Thick Lentil — 70 TK
- Vegetable Lentil — 70 TK
- Tomato Lentil — 70 TK
- Bottle Gourd Lentil — 70 TK

### Snacks (22 items)

- Soup Noodles — 80 TK
- Egg Noodles — 100 TK
- Vegetable Noodles — 100 TK
- Vegetable, Egg, Chicken Noodles — 140 TK
- Vegetable Soup — 100 TK
- Chicken Soup — 130 TK
- Chicken & Vegetable Soup — 150 TK
- Chicken Chowmein — 150 TK
- Boiled Chola (But) — 50 TK
- Chola Bhuna (But) — 80 TK
- Vegetable Roll — 50 TK
- Chicken & Vegetable Roll — 70 TK
- Vegetable Samucha — 40 TK
- Chicken & Vegetable Samucha — 70 TK
- French Fry — 80 TK
- Chicken Fry — 110 TK
- Chicken Pasta — 150 TK
- Chicken Mini Burger — 120 TK
- Sandwich — 130 TK
- Fuchka — 100 TK
- Chotpoti — 100 TK
- Yogurt & Flattened Rice (Doi Chira) — 150 TK

### Snacks and Side (22 items)

- Homemade Salty Nimky (250Gram) — 150 TK
- Homemade Egg Pitha (250Gram) — 200 TK
- Homemade Chicken Ball (5Ps) — 70 TK
- Homemade Chicken Momo (6Ps) — 120 TK
- Homemade Haleem — 200 TK
- Fulkopir Pakora — 40 TK
- Lentil (Dal) Pakora — 40 TK
- Vegetable Pakora — 40 TK
- Alur Chop — 40 TK
- Beguni — 40 TK
- Salty Mera Pitha — 50 TK
- Sweet Mera Pitha — 70 TK
- Dim Chop — 60 TK
- Steam Sesame (Til) Pitha — 55 TK
- Soaked Chitoi Pitha — 55 TK
- Bhapa Pitha — 55 TK
- Teler Pitha — 55 TK
- Patishapta Pitha — 90 TK
- Coconut Puli Pitha — 100 TK
- Chicken Puli Pitha — 100 TK
- Cow's Meat Pitha Pitha — 140 TK
- Dudh Puli Pitha — 150 TK

### Desserts (6 items)

- Bundia — 100 TK
- Cup Cake — 130 TK
- Milk Lachha Shemai — 130 TK
- Egg Pudding — 150 TK
- Milk Lachha Special Shemai — 160 TK
- Milk & Aromatic Rice Pudding (Payesh) — 170 TK

### Pickle & Chutney (9 items)

- Coriander Chutney — 30 TK
- Boiled Jolpai Bhorta — 60 TK
- Jolpai Achar — 60 TK
- Tamarind Pickle — 60 TK
- Chaltar Achar — 100 TK
- Tok Boroi Pickle — 60 TK
- Wood Apple Bhorta — 80 TK
- Am Er Achar — 60 TK
- Am Vorta — 60 TK

### Water & Drinks (12 items)

- Water (500ML/1Litre) — 19/39 TK
- Mojo (500ML/1Litre) — 29/59 TK
- Tea — 15 TK
- Milk Tea — 30 TK
- Malai Tea — 50 TK
- Black Coffee — 30 TK
- Milk Coffee — 40 TK
- Lemonade — 60 TK
- Cold Coffee — 100 TK
- Lacchi — 100 TK
- Chocolate Milkshake — 100 TK
- Mango Juice — 100 TK

### Others (5 items)

- One Time Fork & Spoon — 5 TK
- One Time Plate — 10 TK
- One Time Glass with lid — 10 TK
- One Time Box — 10 TK
- One Time Pot with Lid — 15 TK
