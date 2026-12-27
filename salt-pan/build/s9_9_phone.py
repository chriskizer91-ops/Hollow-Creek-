"""Step 9, part 9. The phone has room to spare: on the owner's Pixel 7a a picture of step 9.1 takes 18 to 21 of the 33 ms, at full sharpness, with the battery saver on or off. The top of the
sharpness was still the one of version 11, where the same picture took 48: 489 x 1034 dots on a screen of 1080 x 2282. Now it is 613 x 1294, 56% more dots, which by the card's own row
("30% of the sharpness", 51% of the dots, 3.1 ms) costs 3 to 4 ms. Pictures that come late still bring it down, to the same lowest as before."""
def apply(r,S):
    r("fogDiv: 4, ssr: 26, mb: 0, maxScale: 0.68, dpr: 1.75,","fogDiv: 4, ssr: 26, mb: 0, maxScale: 0.85, dpr: 1.75,")
    r("const BUDGET_DEF={scale:.68,","const BUDGET_DEF={scale:.85,")
    # the self-tuning (shorter shadows, simpler palms) begins and ends where it did, in dots: a phone that settles between the old top and the new one keeps everything
    r("HCSELF.up=RESO.scale>=RESO.max-.001&&","HCSELF.up=RESO.scale>=(budgetOn()?Math.min(RESO.max,.68):RESO.max)-.001&&")
    r("const low=RESO.scale<RESO.max*.80,","const low=RESO.scale<(budgetOn()?Math.min(RESO.max,.68):RESO.max)*.80,")
    r("const ML_BUILD='Salt Pan · step 9.1';","const ML_BUILD='Salt Pan · step 9.2';")
