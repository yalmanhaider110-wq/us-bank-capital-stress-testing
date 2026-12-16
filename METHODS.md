# Method and model checks

## 1. Reproduce the company's published waterfall

Figure 5-1 attributes the movement from 22.6% to 17.8% to pre-provision net revenue (−40 bp), trading and counterparty losses (−190 bp), preferred dividends (−80 bp), credit provisions (−90 bp), changes in RWA (−50 bp) and taxes (−30 bp). These effects sum to −480 bp. This is the company's attribution within its own projection. The comparison between the two models uses a separate endpoint identity.

## 2. Attribute the endpoint difference

Let $C$ be CET1 capital in billions and $R$ be RWA in billions. A subscript $b$ denotes the bank and $f$ denotes the Fed. The ratio is $C/R$. Infer each capital balance as its published ratio times its published RWA, using the ratio as a fraction. Both models share the same starting data.

The effect of replacing capital depends on which denominator is held fixed. Replacing capital first gives about +543 bp at the Fed denominator. Replacing it last gives about +480 bp at the company denominator. Give both orders equal weight (the two-variable Shapley decomposition):

$$
N=10{,}000\,(C_b-C_f)\frac{1/R_b+1/R_f}{2}
$$

$$
D=10{,}000\,\frac{C_b+C_f}{2}\left(1/R_b-1/R_f\right)
$$

$N+D$ is the end-ratio difference in basis points. The capital effect is **+511 bp**, the RWA effect **−201 bp**. The two terms sum to **+310 bp**. These contributions describe arithmetic sensitivity to different balance sheets. The intermediate level in the waterfall is an attribution step.

## 3. Reconcile the numerator to disclosed income

Use the reported nine-quarter pre-tax totals. The company-minus-Fed difference is **+$889m**. The rounded line items give differences of +$325m in pre-provision net revenue, +$365m in credit provisions, +$99m in trading and counterparty losses, and +$200m in other losses. Securities losses contribute zero at displayed precision. The line-to-total adjustment is **−$100m**. The $365m and $325m estimates are too close to rank reliably at the Fed's publication precision.

Implied terminal CET1 differs by **$2,284m**. Subtracting the published pre-tax differential leaves **$1,395m**. This is the combined effect of all other capital movements and rounding, conditional on a common starting point. Applying the same average reciprocal-RWA weight to these two dollar amounts splits the +511 bp numerator effect into about +199 bp of pre-tax income and +312 bp of remaining movements. This allocation uses gross pre-tax dollars. Any tax effect stays in the remainder. Treating the whole remainder as tax expense, or assigning it to a particular model assumption, would require additional evidence.

Fed trading and counterparty losses include mark-to-market, valuation adjustments and counterparty default. Published categories can differ in scope across models. Similar aggregate losses can also conceal offsetting differences between desks and individual risk factors. The RWA gap identifies a difference in projected exposures or risk weights at the aggregate level. Its composition requires more detailed disclosures.

## 4. Measure publication precision

Each ending ratio is displayed to 0.1 percentage point and each RWA balance to $0.1bn. Under nearest rounding, allow ±0.05 percentage point and ±$0.05bn on each input. Evaluate all 16 corners. The implied capital gap spans **$2.223bn to $2.345bn**. These are deterministic bounds from display precision. They exclude model risk, scenario uncertainty and any rounding correlations. Since the ratios and RWA are positive, the extrema of the products are at the corners.

Fed pre-tax income is rounded to $0.1bn and company income to $1m. Allowing rounding in both pre-tax totals as well as both endpoints leaves a conservative residual range of approximately **$1.28bn to $1.51bn**. Extra displayed digits in the CSVs support reproducibility.

## 5. Reverse stress at a fixed endpoint

For an additional after-tax loss $L$, an RWA shock $g$ (fraction), and a threshold $t$ (fraction):

$$
R'=R(1+g),\qquad C'=C-L,\qquad H=C'-tR'
$$

The maximum loss before reaching the threshold is $L^*=C-tR(1+g)$. Positive $H$ is remaining dollar headroom. Negative $H$ is a shortfall. If $L^*$ is negative, the RWA shock alone has already put the ratio below threshold. The frontier chart uses absolute capital and RWA so the two published estimates can appear on common axes. Points below the line $C=tR$ breach the selected threshold.

The starting point is already stressed. Each user shock is incremental to that endpoint. The exercise holds other capital flows fixed, treats any tax effect as embedded in the loss, and varies RWA independently. It does not model recovery, portfolio rebalancing, regulatory responses or probability. A quarterly reverse stress would require capital and RWA paths matched by date for both models.

## 6. Validation

The tests check the published company waterfall, distinguish minima from endpoints, recover the ratio difference in either substitution order, verify symmetry when models are swapped, preserve the income line-to-total discrepancy, and evaluate stresses exactly on and on either side of the breach boundary. The live browser uses the same exported endpoints as the Python scenario calculator.

[Transcription notes and original publications](data/README.md)
