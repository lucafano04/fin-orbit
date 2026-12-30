# premium-service

Calculate the premium for the policies (port 8103).

- `POST /calculate-esa`: premium for asteroid(s) in the ESA risk list
- `POST /calculate-nasa`: all close approaches (according to NASA) and potential impacts (according to ESA) within a specified date range (maximum 7 days). **This insurance is called RANGE in the PCS**.

## Formula
### ESA:

$\text{Total Premium} = \text{Total CoC} + \sum (\text{ Single Asteroid Premium}) $

**N.B.** by default inverse Betteridge factor is always applied.

$\text{Single Asteroid Premium} = (\text{Impact Probability} ^ \text{ Inverse Betteridge Factor}) * \text{Coverage Amount}$

- `Impact Probability` is the probability of impact, based on the asteroid's energy and coverage type.
- `Inverse Betteridge Factor`: a factor based on the [Betteridge law](https://en.wikipedia.org/wiki/Betteridge's_law_of_headlines) to increase the impact probability (by deafaul is $0.3$)

$\text{Total CoC} =(\text{ Coverage amount } * \text{ Annual rate})*\frac{1-(1 + \text{Bond Annual Rate}) ^ \text{- Years until impact}}{ \text{Bond Annual Rate}} * (1 + \text{Bond Annual Rate}) ^ \text{- Years until impact}$
- `Coverage amount` is the amount that the insurance will pay
- `Annual rate` is the cost of money based on the Palermo Scale (if the impact is more probable the cost increase)
- `Bond Annual Rate` is the interest on safe bonds (by default is $4.20\%$)
- `Years until impact`: the time before impact, used to apply a discount for customers buying policies earlier.

### RANGE (NASA)
In this case we calculate the probability of an impact from at least one asteroid in the list of all close approach or potential imapact within the specified date range.

Given that NASA provides only close approaches (and therefore no impact probability) the following formula is used to obtain one from the miss distance in lunar distances

$\text{probability of 1 impact} = \min(1,1\times 10^{-5} * (1 + \text{Dunning Kruger Factor}) * (\frac{1}{\text{Miss Distance} ^ 2}) * m\_pha)$
- `Dunning Kruger Factor`: a factor, based on the [Dunning Kruger Effect](https://en.wikipedia.org/wiki/Dunning%E2%80%93Kruger_effect), that mistrusts NASA's calculation on the miss distance
- `Miss Distance`: the miss distance in lunar distances
- `m_pha`: a factor that increase the probability if the asteroid is considered dangerous.

Then the *Total Probability* is obtained by calculating the probability that at least $1$ asteroid impact the protected asset.
This probability is then used for calculating the premium:

$\text{Premium} = (\text{Total Probability} ^ \text{ Inverse Betteridge Factor}) * \text{Coverage Amount}$
- `Total Probability` is the probability of at least $1$ impact.
- `Inverse Betteridge Factor`: a factor based on the [Betteridge law](https://en.wikipedia.org/wiki/Betteridge's_law_of_headlines) to increase the impact probability (by deafaul is $0.3$)

Then the total premium is:
$\text{Total Premium} = \text{Premium} + \text{CoC}$

With $\text{CoC}$ calculated as:

$\text{CoC} =(\text{ Coverage amount } * \text{ Annual rate}) * \max{1, \frac{Days}{365.25}}* (1 + \text{Bound Annual Rate}) ^ \text{-Years until impact}$
- `Coverage amount` is the amount that the insurance will pay
- `Annual rate` is the cost of money based on the Palermo Scale (if the impact is more probable the cost increase)
- `Days`: the total number of days covered by the policy
- `Bound Annual Rate` is the interest on safe bound (by default is $4.20\%$)
- `Years until impact`: time before impact, used to apply a discount for customers buying policies earlier.


---
All constant values are set in `app/core/config.py`



