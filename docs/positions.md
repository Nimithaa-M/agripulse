# AgriPulse: setup guide and visual positions

Canvas size for every page: **1920 × 1080** (Page view → Canvas settings → Type: Custom, Width 1920, Height 1080).

## One-time setup

1. View → Themes → Browse for themes → import `agripulse_teal_theme.json`.
2. On each page, click an empty spot, then Format → Canvas background → Image → pick that page's `_bg.png`. Set Image fit to **Fit** and Transparency to **0%**.
3. Delete the old rectangles, heading text boxes and the old page navigator. The image draws all of them.
4. Add each visual below and set Format → General → Properties → X, Y, Width, Height exactly as listed. Leave visual titles off (the frame title is drawn in the image).
5. Header animation: Insert → Image → `header_anim.gif`. Set X 0, Y 0, Width 1920, Height 110. Send it to back, above the background only. If the GIF does not move in your Power BI build, nothing is lost: the same header is already drawn (still) in the background.
6. Navigation: Insert → Buttons → Blank, four times. On each: Style → Fill → transparency 100%, Border off. Action → Type: Page navigation → Destination: the page shown in the table. Then set the hover effect (next section).

## Hover effect on navigation buttons

Select a button → Format → Style → Apply settings to: **Hover** → Fill on, colour `#F2994A`, transparency 75%. Optionally add Shadow on for the Hover state. Each button then lights up as the pointer moves over it. Power BI has no other on-hover animation.

## Navigation buttons (same on all four pages)

| Button | Destination page | X | Y | Width | Height |
|---|---|---|---|---|---|
| Price Trends | Price Trends | 20 | 180 | 210 | 68 |
| State Gap | State Gap | 20 | 272 | 210 | 68 |
| Forecast | Forecast | 20 | 364 | 210 | 68 |
| Markets | Markets | 20 | 456 | 210 | 68 |

The highlighted pill is drawn in each page's background, so the active page always shows in orange.

## Page 1: Price Trends  (`page1_prices_bg.png`)

| Frame title | Power BI visual | X | Y | Width | Height |
|---|---|---|---|---|---|
| Commodity | Slicer (Dropdown) | 278 | 182 | 364 | 50 |
| Kerala avg price | Card | 688 | 170 | 204 | 62 |
| Tamil Nadu avg price | Card | 937 | 170 | 204 | 62 |
| State gap | Card | 1186 | 170 | 204 | 62 |
| Volatility (CV) | Card | 1435 | 170 | 204 | 62 |
| Days tracked | Card | 1684 | 170 | 204 | 62 |
| Price trend · Kerala vs Tamil Nadu | Line chart | 278 | 312 | 744 | 300 |
| Monthly average by state | Clustered column chart | 1058 | 312 | 454 | 300 |
| Price share by commodity | Donut chart | 1548 | 312 | 344 | 300 |
| Seasonal price band | Area chart | 278 | 692 | 604 | 350 |
| Commodity × month heatmap | Matrix (conditional formatting) | 918 | 692 | 974 | 350 |

## Page 2: State Gap  (`page2_state_gap_bg.png`)

| Frame title | Power BI visual | X | Y | Width | Height |
|---|---|---|---|---|---|
| Avg premium (Kerala − TN) | Card | 288 | 170 | 366 | 62 |
| Widest gap commodity | Card | 699 | 170 | 366 | 62 |
| Days Kerala dearer | Card | 1110 | 170 | 366 | 62 |
| Days Tamil Nadu dearer | Card | 1521 | 170 | 366 | 62 |
| Premium by commodity | Clustered bar chart | 278 | 312 | 684 | 320 |
| Kerala vs Tamil Nadu price | Scatter chart | 998 | 312 | 434 | 320 |
| Gap weight by commodity | Treemap | 1468 | 312 | 424 | 320 |
| Gap table | Table (icons on gap) | 278 | 712 | 784 | 330 |
| Monthly gap trend | Column chart | 1098 | 712 | 794 | 330 |

## Page 3: Forecast  (`page3_forecast_bg.png`)

| Frame title | Power BI visual | X | Y | Width | Height |
|---|---|---|---|---|---|
| Commodity | Slicer (Dropdown) | 278 | 182 | 364 | 50 |
| Model MAE | Card | 688 | 170 | 266 | 62 |
| Naive MAE | Card | 999 | 170 | 266 | 62 |
| Improvement vs naive | Card | 1310 | 170 | 266 | 62 |
| Forecast horizon | Card | 1621 | 170 | 266 | 62 |
| Actual vs predicted vs naive | Line chart | 278 | 312 | 1084 | 340 |
| MAE · model vs naive | Clustered column chart | 1398 | 312 | 494 | 340 |
| Accuracy vs target | Gauge | 278 | 732 | 424 | 310 |
| Predicted vs actual | Scatter chart | 738 | 732 | 544 | 310 |
| Forecast table | Table | 1318 | 732 | 574 | 310 |

## Page 4: Markets  (`page4_markets_bg.png`)

| Frame title | Power BI visual | X | Y | Width | Height |
|---|---|---|---|---|---|
| State | Slicer (Tile) | 278 | 182 | 384 | 50 |
| Commodity | Slicer (Dropdown) | 698 | 182 | 384 | 50 |
| Markets tracked | Card | 1128 | 170 | 223 | 62 |
| Top market gap | Card | 1396 | 170 | 223 | 62 |
| Avg spread | Card | 1664 | 170 | 223 | 62 |
| Top 10 markets by avg price | Clustered bar chart | 278 | 312 | 684 | 340 |
| Market × commodity heatmap | Matrix (conditional formatting) | 998 | 312 | 894 | 340 |
| State mix by commodity | 100% stacked bar chart | 278 | 732 | 584 | 310 |
| Arbitrage opportunity funnel | Funnel | 898 | 732 | 404 | 310 |
| Arbitrage gap table | Table | 1338 | 732 | 554 | 310 |

## Visual formatting tips

- Kerala = teal `#0E7C86`, Tamil Nadu = orange `#F2994A`. Set these two series colours by hand on every chart that splits by state.
- Heatmaps: Matrix → Cell elements → Background colour → Gradient. Page 1 uses white → mint → teal → deep teal. Page 4 uses cream → yellow → orange → burnt orange.
- Gap table arrows: Conditional formatting → Icons on the Gap column (up arrow when positive, down when negative).
- Cards: turn the category label off; the label is drawn in the frame.
- Page 4 (Markets) needs an average-price-by-market view in your database before the visuals have data.
