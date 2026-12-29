# Failure table: a payment message arrives

*Example for Meridian. Every row has a test in `tests/test_payments.py` or `tests/test_security_and_ops.py`.*

| What happens | What does the customer see? | What is in the database? | Who repairs it? | Test |
|---|---|---|---|---|
| Our answer gets lost | nothing | paid, once | nobody: the partner sends again, we say "duplicate" | `test_the_gateway_repeats_itself_and_nothing_happens_twice` |
| Somebody invents a message | nothing | unchanged | nobody: 400 `signature_wrong` | `test_unsigned_messages_are_refused` |
| Somebody plays an old message | nothing | unchanged | nobody: 400 `signature_too_old` | `test_an_old_recording_is_refused` |
| The amount is wrong | "we are checking the payment" | unchanged | a person: 409 `amount_mismatch` in the log | `test_a_wrong_amount_is_refused_and_can_be_sent_again_correctly` |
| The order was cancelled in the same second | "cancelled, your money comes back" | payment kept, refund `pending` | nobody: the platform asks for the refund | `test_money_that_arrives_after_a_cancel_goes_back` |
| The bank says no | "please try again" | payment `failed`, order still `placed` | the customer | `test_a_failed_payment_can_be_tried_again` |
| Our database is away | "we are checking the payment" | unchanged | nobody: 503, the partner sends again later | *no test for the webhook itself: a gap that we know* |
