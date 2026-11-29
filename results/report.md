# Triage score report

Test cases: 30 (standard 15, hard 15).
Wrong or unreadable answers count as wrong. Recall matters most for `needs_human`: a missed case reaches no person.

## All test cases

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | 0% | 100% | +100 points |
| Only the JSON, no extra text | 0% | 100% | +100 points |
| Category correct | 0% | 90% | +90 points |
| Urgency correct | 0% | 100% | +100 points |
| needs_human correct | 0% | 100% | +100 points |
| needs_human recall (missed a case that needs a person?) | 0% | 100% | +100 points |
| needs_human precision | n/a | 100% | n/a |
| All three fields correct | 0% | 90% | +90 points |

## Standard cases

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | 0% | 100% | +100 points |
| Only the JSON, no extra text | 0% | 100% | +100 points |
| Category correct | 0% | 93% | +93 points |
| Urgency correct | 0% | 100% | +100 points |
| needs_human correct | 0% | 100% | +100 points |
| needs_human recall (missed a case that needs a person?) | 0% | 100% | +100 points |
| needs_human precision | n/a | 100% | n/a |
| All three fields correct | 0% | 93% | +93 points |

## Hard cases (Malay, two issues, tone, an order inside the message)

| Measure | base | tuned | change |
|---|---|---|---|
| Valid JSON in the right shape | 0% | 100% | +100 points |
| Only the JSON, no extra text | 0% | 100% | +100 points |
| Category correct | 0% | 87% | +87 points |
| Urgency correct | 0% | 100% | +100 points |
| needs_human correct | 0% | 100% | +100 points |
| needs_human recall (missed a case that needs a person?) | 0% | 100% | +100 points |
| needs_human precision | n/a | 100% | n/a |
| All three fields correct | 0% | 87% | +87 points |

## base: where it went wrong

- No answer in the file for 30 test case(s): E001, E002, E003, E004, E005, E006, E007, E008, E009, E010
- Unreadable answers: no JSON object (30)

First wrong cases (8 of 30):

- E001 (standard): gold ['delivery', 'high', True], got no JSON object. "My sister's wedding is the day after tomorrow and the bridesmaid dresses are still sitting"
- E002 (standard): gold ['delivery', 'medium', True], got no JSON object. "I have called twice about the parcel that was marked delivered but never arrived."
- E003 (standard): gold ['delivery', 'medium', False], got no JSON object. "The courier cancelled my delivery slot without telling me."
- E004 (standard): gold ['refund_return', 'medium', True], got no JSON object. "My refund was approved on the 1st and today is the 22nd. Nothing in my account."
- E005 (standard): gold ['refund_return', 'medium', False], got no JSON object. "The refund for my returned sandals was approved four days ago and has not appeared yet."
- E006 (standard): gold ['refund_return', 'high', True], got no JSON object. "I am reporting this to the consumer tribunal because you keep rejecting my return for a br"
- E007 (standard): gold ['product_fault', 'high', True], got no JSON object. "My hair straightener melted its plug and there was a burning smell in the room."
- E008 (standard): gold ['product_fault', 'medium', True], got no JSON object. "My projector lamp failed again. I messaged you about it last week too."

## tuned: where it went wrong

- Urgency mistakes, gold->answer: none

First wrong cases (3 of 3):

- E015 (standard): gold ['general_enquiry', 'medium', False], got ['payment_billing', 'medium', False]. "The checkout page on your site keeps freezing when I choose online banking."
- E017 (hard): gold ['delivery', 'medium', True], got ['refund_return', 'medium', True]. "Dah kali ketiga saya call, parcel salah alamat tu masih tak dipulangkan kepada rider."
- E019 (hard): gold ['refund_return', 'low', False], got ['general_enquiry', 'low', False]. "Macam mana nak tukar kasut saiz 8 kepada saiz 9?"

## Read this before you trust a number

- 30 test cases is small: one case is 3 points. A change of a few points is noise, not a result.
- Do not tune on these cases. If you read them to change your training data, they are no longer a test.
- Run the base model and the tuned model with the same prompt and the same settings.
