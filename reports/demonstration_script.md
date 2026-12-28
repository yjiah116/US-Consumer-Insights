# Demonstration script

This is a suggested two-to-three-minute walkthrough. It has not been recorded.

I built this independent project to understand how U.S. adults responded to higher prices and how a retailer could use that information to plan customer research. I used the Federal Reserve's 2025 Survey of Household Economics and Decisionmaking, collected through Ipsos KnowledgePanel. The final sample includes 12,934 respondents.

I started with the official Stata dataset after documenting a parsing issue in the CSV. I kept the original files unchanged, used the cross-sectional survey weight, checked five published Federal Reserve benchmarks, and documented the eligible populations and missing values.

My interest in this topic grew after living in Arkansas and moving to Northern Virginia in 2022. I studied marketing before pursuing business analytics, and I wanted to connect questions about consumer choices with quantitative evidence.

On the overview page, 62.2% reported switching to cheaper products, 59.7% reported using less or stopping use, and 45.6% reported delaying a major purchase because of higher prices. These are weighted survey responses, and the price-response questions allow multiple answers.

On the purchase page, I can compare age groups or income groups. The observed rate was 55.2% for ages 35–44 and 24.9% for ages 75 or older. In the full model, the standardized estimates were 50.6% and 33.7%. The gap narrows from 30.4 to 17.0 percentage points when calculated from the unrounded estimates. These are associations, not evidence that age caused the difference.

The income comparison also changed direction when I added current financial circumstances. I included weighting, imputation, and influence checks to show how sensitive the model results are to those choices.

In a focused diagnostic, the high-versus-low income contrast was −12.4 percentage points in the economic-context model. Adding reported emergency funds alone narrowed it to −6.7 points; adding self-assessed financial well-being alone changed it to +7.4 points. These comparisons do not identify a causal reason for the reversal, and exact observed profiles often did not match between the extreme income groups.

For historical context, the share reporting reduced or discontinued product use was 66.3% in 2022 and 59.7% in 2025. These are separately weighted annual estimates, not a within-person change. I also show BLS CPI changes and BEA regional price levels separately; the Washington metro is not the same as Northern Virginia alone.

On the payment page, 16.5% of adults reported using Buy Now, Pay Later. Follow-up questions apply only to the 2,004 past-year users. The most-important-reason item has 69 missing recorded values, and I do not assume why they are missing.

For a retailer, the next step would be customer-specific research: test how easily shoppers find lower-priced options, interview people about major purchases, and check whether payment terms are understood. I have not run those experiments and do not claim a business outcome.

The survey is self-reported and cross-sectional. The available public information did not support fully design-adjusted model uncertainty, and national results do not represent a specific company's customers. The dashboard, code, benchmark checks, and full methodology are available in the project.
