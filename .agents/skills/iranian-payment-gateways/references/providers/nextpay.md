# NextPay (نکست‌پی) · classic HTTP gateway

Set `PAYMENTS_PROVIDER=nextpay` and map the [offline example](../../assets/templates/django/providers/examples/nextpay/.env.example)
to Django settings. This branch implements the classic form API published by
NextPay at `api.nextpay.org/gateway`. Confirm that your merchant account uses
this API generation before integration. The pinned sample does not establish an
NX contract or a separate sandbox, so the adapter rejects `NEXTPAY_SANDBOX=true`.

1. Convert frozen integer IRR to whole tomans for the wire. An amount that is
   not divisible by ten is rejected before recording a creation claim.
2. Form-POST the key, merchant order ID, amount and callback URI to `token.http`.
   Code **−1** with a valid transaction UUID starts checkout at
   `/gateway/payment/{trans_id}`. Preserve the returned ID and merchant reference.
3. Accept form POST at `/payments/callback/nextpay/`. Match the returned
   `order_id` and UUID to the stored attempt. POST the same key, merchant order,
   frozen amount in tomans, and transaction UUID to `verify.http`. Only code
   **0** confirms payment. As in the provider plugin, the verified transaction UUID
   is the receipt. An unexpected or repeated upstream code needs reconciliation.

Sources reviewed 2026-12-01: [NextPay HTTP client and response codes](https://github.com/nextpay-ir/nextpay-php-sample-code/blob/7c6bc460e1ce20c6ffc1bdb0b8a27d469fd2998c/nextpay_payment.php),
[callback sample](https://github.com/nextpay-ir/nextpay-php-sample-code/blob/7c6bc460e1ce20c6ffc1bdb0b8a27d469fd2998c/back.php),
and [NextPay's WooCommerce integration for currency units and receipts](https://github.com/nextpay-ir/wordpress-woocommerce-nextpay-payment-gateway-3.0/blob/507ff4876c18d0d148171d477f8a00fb2b80b706/class-wc-gateway-nextpay.php).
These examples establish the classic protocol. The offline suite cannot establish
the current availability of these legacy endpoints for new merchants.
