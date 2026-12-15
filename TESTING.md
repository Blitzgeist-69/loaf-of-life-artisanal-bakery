# Loaf of Life Artisanal Bakery - Testing

Back to the [README](README.md)

## Contents

* [Automated testing](#automated-testing)
  * [How to run the tests](#how-to-run-the-tests)
  * [Summary](#summary)
  * [Test-driven development](#test-driven-development)
  * [Red-green cycles and commits](#red-green-cycles-and-commits)
  * [Tests by app](#tests-by-app)
* [User story testing](#user-story-testing)
* [Manual feature testing](#manual-feature-testing)
* [Permissions and security testing](#permissions-and-security-testing)
* [Stripe payment testing](#stripe-payment-testing)
* [Email testing](#email-testing)
* [Validator testing](#validator-testing)
* [Lighthouse and accessibility](#lighthouse-and-accessibility)
* [Responsiveness and browsers](#responsiveness-and-browsers)
* [Bugs](#bugs)

**Screenshots:** evidence is saved in [`documentation/testing/`](documentation/testing/). Each "Evidence" link below points to the file name used for that test.

---

## Automated testing

Automated tests use Django's `TestCase` class and the Django test client. Each app keeps its tests in its own folder, in files whose names start with `test_`. Stripe is never called during tests: `unittest.mock.patch` replaces the Stripe calls (`PaymentIntent.create`, `PaymentIntent.modify` and `Refund.create`) so the tests check what would be sent without taking or refunding real payments.

### How to run the tests

With the virtual environment active:

```
python manage.py test
```

Or the tests for one app, for example:

```
python manage.py test checkout
```

Django creates a separate, empty test database for each run and deletes it afterwards, so the tests never touch real data. Tests always run with `DEBUG` off, so they also check the custom error pages.

### Summary

| App | Test file | Tests | Result |
| --- | --- | --- | --- |
| Products | `products/test_models.py` | 16 | Pass |
| Products | `products/test_staff_products.py` | 15 | Pass |
| Products | `products/test_views.py` | 7 | Pass |
| Bag | `bag/test_bag.py` | 23 | Pass |
| Checkout | `checkout/test_cutoff.py` | 7 | Pass |
| Checkout | `checkout/test_models.py` | 6 | Pass |
| Checkout | `checkout/test_staff_orders.py` | 18 | Pass |
| Checkout | `checkout/test_views.py` | 11 | Pass |
| Collection slots | `collections_app/test_slots.py` | 23 | Pass |
| Collection slots | `collections_app/test_staff_slots.py` | 14 | Pass |
| Profiles | `profiles/test_order_changes.py` | 13 | Pass |
| Profiles | `profiles/test_views.py` | 4 | Pass |
| Reviews | `reviews/test_reviews.py` | 24 | Pass |
| Welcome code (discounts) | `discounts/test_discounts.py` | 17 | Pass |
| Home and error pages | `home/test_error_pages.py` | 3 | Pass |
| **Total** | | **201** | **All pass** |

Final run of all the tests:

![All tests passing](documentation/testing/automated/all-tests-passing.png)

### Test-driven development

New behaviour was built test-first, in small red-green cycles:

1. **Red:** write the tests for one piece of behaviour, run them and check they fail for the expected reason (for example `ImportError` before a model exists, `NoReverseMatch` before a URL exists, or an assertion failing). Commit the failing tests.
2. **Green:** write the code that makes them pass, run the whole suite again so nothing else has broken, then commit.

Code copied from Boutique Ado was only changed once a failing test described the change. Pages, styling and templates with no logic of their own were built without tests and checked by hand (see [Manual feature testing](#manual-feature-testing)).

A few tests passed the first time they were run, because the behaviour already worked (for example Category code adapted from Boutique Ado), or because they check data rather than code (the fixture tests). They are marked "Passed when written" below. They are kept because they protect that behaviour from being broken later.

### Red-green cycles and commits

Every cycle can be checked in the commit history: the red commit contains only the failing tests, and the green commit contains the code that makes them pass.

| Cycle | App | What was built | Tests | Red commit (failing tests) | Green commit (code) |
| --- | --- | --- | --- | --- | --- |
| 1 | Products | Product: allergens added, price fields removed | 6 | [`e4ff4fc`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/e4ff4fc) 2026-12-05 | [`034167d`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/034167d) 2026-12-05 |
| 2 | Products | ProductVariant model (sizes and prices) | 3 | [`ede14c6`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/ede14c6) 2026-12-05 | [`eef0807`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eef0807) 2026-12-05 |
| 3 | Products | Unique SKU and one of each size per product | 2 | [`c7abfe3`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c7abfe3) 2026-12-05 | [`ada17d7`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/ada17d7) 2026-12-05 |
| 4 | Products | Sizes listed cheapest first | 2 | [`610d153`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/610d153) 2026-12-05 | [`a312d09`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/a312d09) 2026-12-05 |
| 5 | Bag | Bag lines keyed by size, prices taken from the database | 6 | [`67454bf`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/67454bf) 2026-12-05 | [`29d2146`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/29d2146) 2026-12-05 |
| 6 | Bag | Iced messages: £2 charge, 30 character limit, cakes not sliced | 7 | [`e95390d`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/e95390d) 2026-12-05 | [`45832a4`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/45832a4) 2026-12-05 |
| 7 | Bag | Order limits: 6 of an item, 2 cakes, 12 items | 4 | [`65ad6b6`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/65ad6b6) 2026-12-05 | [`4e6a143`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/4e6a143) 2026-12-05 |
| 8 | Bag | Adjusting and removing bag lines, POST only | 6 | [`04155ed`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/04155ed) 2026-12-05 | [`ca8097b`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/ca8097b) 2026-12-05 |
| 9 | Checkout | Order lines by size with message charge, delivery removed | 6 | [`2528cff`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/2528cff) 2026-12-06 | [`d68baa3`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/d68baa3) 2026-12-06 |
| 10 | Checkout | Creating the order and its lines from the bag at checkout | 5 | [`0ec5eff`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/0ec5eff) 2026-12-06 | [`1bf62a8`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/1bf62a8) 2026-12-06 |
| 11 | Profiles | Profile needs login, no address fields, own orders only | 4 | [`0d9dd01`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/0d9dd01) 2026-12-06 | [`a7cfe68`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/a7cfe68) 2026-12-06 |
| 12 | Collection slots | CollectionSlot model: capacity, no Sundays, end after start | 6 | [`6265926`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/6265926) 2026-12-07 | [`b70558e`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/b70558e) 2026-12-07 |
| 13 | Collection slots | Slot generator for the next 14 days | 5 | [`c6361a9`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c6361a9) 2026-12-07 | [`af1f4ec`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/af1f4ec) 2026-12-07 |
| 14 | Collection slots | Lead times for bread and cakes, Sundays and booking window | 7 | [`f919953`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/f919953) 2026-12-07 | [`a0812ac`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/a0812ac) 2026-12-07 |
| 15 | Collection slots | Full slots, with cancelled orders freeing their place | 5 | [`7fa992c`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/7fa992c) 2026-12-07 | [`7670265`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/7670265) 2026-12-07 |
| 16 | Checkout | Choosing a collection slot at checkout | 6 | [`d1ae6e3`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/d1ae6e3) 2026-12-07 | [`c055107`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c055107) 2026-12-07 |
| 17 | Checkout | Change and cancel cutoff, with the cake rule, in UK time | 7 | [`c85484d`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c85484d) 2026-12-08 | [`1d9c8a0`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/1d9c8a0) 2026-12-08 |
| 18 | Profiles | Customers change their collection slot | 4 | [`8b4922c`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/8b4922c) 2026-12-08 | [`1e380b0`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/1e380b0) 2026-12-08 |
| 19 | Profiles | Customers cancel with a Stripe refund | 5 | [`f280b35`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/f280b35) 2026-12-08 | [`7c0694c`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/7c0694c) 2026-12-08 |
| 20 | Products | Search for cake, bread, loaf, loaves and gateau | 6 (+1 with the fix) | [`bf4c9af`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/bf4c9af) 2026-12-09 | [`eeb129a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eeb129a) 2026-12-09 |
| 21 | Reviews | Review model: 1 to 5 rating, one review per customer | 4 | [`c8b0fa7`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c8b0fa7) 2026-12-09 | [`cd4b602`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/cd4b602) 2026-12-09 |
| 22 | Reviews | Working out who has bought a product | 6 | [`5c2a579`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/5c2a579) 2026-12-09 | [`fb13ca1`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/fb13ca1) 2026-12-09 |
| 23 | Reviews | Buyers post one review | 5 | [`cdfd737`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/cdfd737) 2026-12-09 | [`3c00e11`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/3c00e11) 2026-12-09 |
| 24 | Reviews | Authors edit and delete their own reviews | 5 | [`6b6e8ee`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/6b6e8ee) 2026-12-09 | [`dfcf2be`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/dfcf2be) 2026-12-09 |
| 25 | Reviews | Reviews, average rating and form on the product page | 4 | [`96eba8f`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/96eba8f) 2026-12-09 | [`4f40acd`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/4f40acd) 2026-12-09 |
| 26 | Products | Staff only product pages, 403 for customers | 3 | [`f082272`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/f082272) 2026-12-10 | [`c1df779`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c1df779) 2026-12-10 |
| 27 | Products | Adding a product with its sizes | 4 | [`79d8b81`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/79d8b81) 2026-12-10 | [`634da13`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/634da13) 2026-12-10 |
| 28 | Products | Editing sizes, protecting sizes that have been ordered | 4 | [`0398192`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/0398192) 2026-12-10 | [`db3cc2a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/db3cc2a) 2026-12-10 |
| 29 | Products | Deleting products safely | 4 | [`c6dde60`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c6dde60) 2026-12-10 | [`edd74b7`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/edd74b7) 2026-12-10 |
| 30 | Collection slots | Staff only collection slots page | 3 | [`52f62f2`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/52f62f2) 2026-12-11 | [`b3b83dd`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/b3b83dd) 2026-12-11 |
| 31 | Collection slots | Adding and editing slots | 7 | [`4fd1b5c`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/4fd1b5c) 2026-12-11 | [`eee5f81`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eee5f81) 2026-12-11 |
| 32 | Collection slots | Deleting slots safely | 4 | [`90b48d8`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/90b48d8) 2026-12-11 | [`af9b776`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/af9b776) 2026-12-11 |
| 33 | Welcome code (discounts) | DiscountCode model, one code per customer | 4 | [`6a31181`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/6a31181) 2026-12-12 | [`13c7679`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/13c7679) 2026-12-12 |
| 34 | Welcome code (discounts) | Welcome code created and emailed on email confirmation | 4 | [`702c931`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/702c931) 2026-12-12 | [`5614331`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/5614331) 2026-12-12 |
| 35 | Welcome code (discounts) | Applying a welcome code in the bag | 5 | [`d709923`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/d709923) 2026-12-13 | [`f7235aa`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/f7235aa) 2026-12-13 |
| 36 | Welcome code (discounts) | Using up the code with a paid order | 4 | [`462b834`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/462b834) 2026-12-13 | [`d079840`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/d079840) 2026-12-13 |
| 37 | Checkout | Staff daily orders page with baking list | 11 | [`81f83ca`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/81f83ca) 2026-12-13 | [`5a17940`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/5a17940) 2026-12-13 |
| 38 | Checkout | Staff mark orders ready and collected | 7 | [`08843c7`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/08843c7) 2026-12-13 | [`eb45da7`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eb45da7) 2026-12-13 |
| 39 | Home and error pages | Custom 403, 404 and 500 pages | 3 | [`fd548c3`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/fd548c3) 2026-12-13 | [`c37772f`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c37772f) 2026-12-13 |
| 40 | Profiles | Welcome code given back when an order is cancelled | 2 | [`ceaf9a2`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/ceaf9a2) 2026-12-14 | [`412f132`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/412f132) 2026-12-14 |
| 41 | Profiles | Cancellation email | 2 | [`7d80a5e`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/7d80a5e) 2026-12-14 | [`c40db8c`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/c40db8c) 2026-12-14 |

**Not a red-green cycle:** [`ef1326a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/ef1326a) "Add product fixture tests" added 3 tests that check the fixture data loads correctly. They passed when written.

**Added with a fix:** `test_search_for_loaf_finds_all_six_loaves` was added in [`eeb129a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eeb129a), with the fix it tests, once manual testing showed "loaf" didn't find Traditional Sourdough.

### Tests by app

"Cycle" links each test to the red-green cycle above that introduced it.

#### Products

File: `products/test_models.py`. 16 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `CategoryModelTests` | `test_str_returns_name` | `__str__` returns name | Passed when written (cycle 1) | Pass |
| `CategoryModelTests` | `test_get_friendly_name` | Get friendly name | Passed when written (cycle 1) | Pass |
| `ProductModelTests` | `test_str_returns_name` | `__str__` returns name | Test-first, cycle 1 | Pass |
| `ProductModelTests` | `test_allergens_are_required` | Allergens are required | Test-first, cycle 1 | Pass |
| `ProductModelTests` | `test_sku_and_image_are_optional` | SKU and image are optional | Test-first, cycle 1 | Pass |
| `ProductModelTests` | `test_product_has_no_price_field` | Product has no price field | Test-first, cycle 1 | Pass |
| `ProductVariantModelTests` | `test_str_shows_product_and_size` | `__str__` shows product and size | Test-first, cycle 2 | Pass |
| `ProductVariantModelTests` | `test_size_must_be_one_of_the_four_choices` | Size must be one of the four choices | Test-first, cycle 2 | Pass |
| `ProductVariantModelTests` | `test_price_must_be_at_least_one_penny` | Price must be at least one penny | Test-first, cycle 2 | Pass |
| `ProductVariantModelTests` | `test_sku_must_be_unique` | SKU must be unique | Test-first, cycle 3 | Pass |
| `ProductVariantModelTests` | `test_product_cannot_have_the_same_size_twice` | Product cannot have the same size twice | Test-first, cycle 3 | Pass |
| `ProductVariantModelTests` | `test_variants_are_listed_cheapest_first` | Variants are listed cheapest first | Test-first, cycle 4 | Pass |
| `ProductVariantModelTests` | `test_deleting_a_product_deletes_its_variants` | Deleting a product deletes its variants | Passed when written (cycle 4) | Pass |
| `ProductFixtureTests` | `test_fixtures_load_the_expected_counts` | Fixtures load the expected counts | Passed when written (fixture check) | Pass |
| `ProductFixtureTests` | `test_breads_come_in_half_and_full_loaves` | Breads come in half and full loaves | Passed when written (fixture check) | Pass |
| `ProductFixtureTests` | `test_cakes_come_in_6_and_8_inch` | Cakes come in 6 and 8 inch | Passed when written (fixture check) | Pass |

File: `products/test_staff_products.py`. 15 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `StaffAccessTests` | `test_visitor_is_sent_to_log_in` | Visitor is sent to log in | Test-first, cycle 26 | Pass |
| `StaffAccessTests` | `test_customer_gets_403` | Customer gets 403 | Test-first, cycle 26 | Pass |
| `StaffAccessTests` | `test_staff_who_are_not_superusers_can_open_them` | Staff who are not superusers can open them | Test-first, cycle 26 | Pass |
| `AddProductTests` | `test_staff_can_add_a_product_with_two_sizes` | Staff can add a product with two sizes | Test-first, cycle 27 | Pass |
| `AddProductTests` | `test_product_without_a_size_is_refused` | Product without a size is refused | Test-first, cycle 27 | Pass |
| `AddProductTests` | `test_the_same_size_twice_is_refused` | The same size twice is refused | Test-first, cycle 27 | Pass |
| `AddProductTests` | `test_customer_cannot_add_a_product` | Customer cannot add a product | Test-first, cycle 27 | Pass |
| `EditProductTests` | `test_staff_can_change_a_size_price` | Staff can change a size price | Test-first, cycle 28 | Pass |
| `EditProductTests` | `test_staff_can_remove_a_size_that_has_not_been_ordered` | Staff can remove a size that has not been ordered | Test-first, cycle 28 | Pass |
| `EditProductTests` | `test_a_size_that_has_been_ordered_cannot_be_removed` | A size that has been ordered cannot be removed | Test-first, cycle 28 | Pass |
| `EditProductTests` | `test_removing_every_size_is_refused` | Removing every size is refused | Test-first, cycle 28 | Pass |
| `DeleteProductTests` | `test_delete_asks_for_confirmation_first` | Delete asks for confirmation first | Test-first, cycle 29 | Pass |
| `DeleteProductTests` | `test_staff_can_delete_a_product_never_ordered` | Staff can delete a product never ordered | Test-first, cycle 29 | Pass |
| `DeleteProductTests` | `test_a_product_that_has_been_ordered_cannot_be_deleted` | A product that has been ordered cannot be deleted | Test-first, cycle 29 | Pass |
| `DeleteProductTests` | `test_customer_cannot_delete_a_product` | Customer cannot delete a product | Test-first, cycle 29 | Pass |

File: `products/test_views.py`. 7 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ProductSearchTests` | `test_search_for_cake_finds_victoria_sponge` | Search for cake finds Victoria Sponge | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_for_cake_finds_all_four_cakes` | Search for cake finds all four cakes | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_for_bread_finds_all_six_loaves` | Search for bread finds all six loaves | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_still_finds_products_by_name` | Search still finds products by name | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_for_loaves_finds_all_six_loaves` | Search for loaves finds all six loaves | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_for_gateau_without_accent_finds_black_forest` | Search for gateau without accent finds Black Forest | Test-first, cycle 20 | Pass |
| `ProductSearchTests` | `test_search_for_loaf_finds_all_six_loaves` | Search for loaf finds all six loaves | Added with the fix [`eeb129a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/eeb129a) | Pass |

![Products tests passing](documentation/testing/automated/products-tests.png)

#### Bag

File: `bag/test_bag.py`. 23 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `AddBreadTests` | `test_adding_bread_creates_a_line_for_that_size` | Adding bread creates a line for that size | Test-first, cycle 5 | Pass |
| `AddBreadTests` | `test_sliced_and_unsliced_are_separate_lines` | Sliced and unsliced are separate lines | Test-first, cycle 5 | Pass |
| `AddBreadTests` | `test_adding_the_same_line_again_adds_to_its_quantity` | Adding the same line again adds to its quantity | Test-first, cycle 5 | Pass |
| `AddBreadTests` | `test_size_from_another_product_is_refused` | Size from another product is refused | Test-first, cycle 5 | Pass |
| `AddBreadTests` | `test_bread_ignores_an_iced_message` | Bread ignores an iced message | Test-first, cycle 5 | Pass |
| `AddBreadTests` | `test_price_comes_from_the_size_not_the_page` | Price comes from the size not the page | Test-first, cycle 5 | Pass |
| `IcedMessageTests` | `test_cake_with_a_message_costs_two_pounds_more` | Cake with a message costs £2 more | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_cake_without_a_message_has_no_charge` | Cake without a message has no charge | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_extra_spaces_are_removed_from_the_message` | Extra spaces are removed from the message | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_message_over_30_characters_is_refused` | Message over 30 characters is refused | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_message_of_exactly_30_characters_is_accepted` | Message of exactly 30 characters is accepted | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_same_cake_with_two_messages_makes_two_lines` | Same cake with two messages makes two lines | Test-first, cycle 6 | Pass |
| `IcedMessageTests` | `test_cakes_cannot_be_sliced` | Cakes cannot be sliced | Test-first, cycle 6 | Pass |
| `OrderLimitTests` | `test_seventh_of_one_item_is_refused` | Seventh of one item is refused | Test-first, cycle 7 | Pass |
| `OrderLimitTests` | `test_third_cake_is_refused` | Third cake is refused | Test-first, cycle 7 | Pass |
| `OrderLimitTests` | `test_thirteenth_item_is_refused` | Thirteenth item is refused | Test-first, cycle 7 | Pass |
| `OrderLimitTests` | `test_quantity_below_one_is_refused` | Quantity below one is refused | Test-first, cycle 7 | Pass |
| `AdjustAndRemoveTests` | `test_adjust_changes_the_quantity` | Adjust changes the quantity | Test-first, cycle 8 | Pass |
| `AdjustAndRemoveTests` | `test_adjust_to_zero_removes_the_line` | Adjust to zero removes the line | Test-first, cycle 8 | Pass |
| `AdjustAndRemoveTests` | `test_adjust_above_six_is_refused` | Adjust above six is refused | Test-first, cycle 8 | Pass |
| `AdjustAndRemoveTests` | `test_adjust_to_a_third_cake_is_refused` | Adjust to a third cake is refused | Test-first, cycle 8 | Pass |
| `AdjustAndRemoveTests` | `test_remove_deletes_only_that_line` | Remove deletes only that line | Test-first, cycle 8 | Pass |
| `AdjustAndRemoveTests` | `test_bag_changes_must_be_posted` | Bag changes must be POSTed | Test-first, cycle 8 | Pass |

![Bag tests passing](documentation/testing/automated/bag-tests.png)

#### Checkout

File: `checkout/test_cutoff.py`. 7 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ChangeCutoffTests` | `test_bread_order_cutoff_is_6pm_the_day_before` | Bread order cutoff is 6pm the day before | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_bread_order_can_change_at_5pm_but_not_7pm_day_before` | Bread order can change at 5pm but not 7pm day before | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_cake_order_cutoff_is_6pm_two_days_before` | Cake order cutoff is 6pm two days before | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_mixed_order_uses_the_cake_cutoff` | Mixed order uses the cake cutoff | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_cutoff_is_6pm_uk_time_either_side_of_clock_change` | Cutoff is 6pm UK time either side of clock change | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_cancelled_order_cannot_be_changed` | Cancelled order cannot be changed | Test-first, cycle 17 | Pass |
| `ChangeCutoffTests` | `test_order_without_a_slot_cannot_be_changed` | Order without a slot cannot be changed | Test-first, cycle 17 | Pass |

File: `checkout/test_models.py`. 6 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `OrderModelTests` | `test_new_order_gets_an_order_number` | New order gets an order number | Test-first, cycle 9 | Pass |
| `OrderModelTests` | `test_new_order_status_is_paid` | New order status is paid | Test-first, cycle 9 | Pass |
| `OrderModelTests` | `test_line_total_uses_the_variant_price` | Line total uses the variant price | Test-first, cycle 9 | Pass |
| `OrderModelTests` | `test_iced_message_adds_two_pounds_per_cake` | Iced message adds £2 per cake | Test-first, cycle 9 | Pass |
| `OrderModelTests` | `test_order_total_is_the_sum_of_its_lines` | Order total is the sum of its lines | Test-first, cycle 9 | Pass |
| `OrderModelTests` | `test_order_has_no_delivery_or_address_fields` | Order has no delivery or address fields | Test-first, cycle 9 | Pass |

File: `checkout/test_staff_orders.py`. 18 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `DailyOrdersPageTests` | `test_visitor_is_sent_to_log_in` | Visitor is sent to log in | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_customer_is_refused` | Customer is refused | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_staff_see_the_page` | Staff see the page | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_shows_todays_orders_by_default` | Shows today's orders by default | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_cancelled_orders_are_left_out` | Cancelled orders are left out | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_orders_are_in_collection_time_order` | Orders are in collection time order | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_another_day_can_be_chosen` | Another day can be chosen | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_a_bad_date_shows_today` | A bad date shows today | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_links_to_the_days_either_side` | Links to the days either side | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_baking_list_adds_up_each_item` | Baking list adds up each item | Test-first, cycle 37 | Pass |
| `DailyOrdersPageTests` | `test_baking_list_leaves_out_cancelled_orders` | Baking list leaves out cancelled orders | Test-first, cycle 37 | Pass |
| `OrderStatusTests` | `test_staff_can_mark_an_order_ready` | Staff can mark an order ready | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_staff_can_mark_an_order_collected` | Staff can mark an order collected | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_staff_cannot_cancel_here` | Staff cannot cancel here | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_cancelled_order_cannot_be_changed` | Cancelled order cannot be changed | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_customer_cannot_change_status` | Customer cannot change status | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_status_can_only_be_changed_by_post` | Status can only be changed by POST | Test-first, cycle 38 | Pass |
| `OrderStatusTests` | `test_returns_to_that_days_orders` | Returns to that day's orders | Test-first, cycle 38 | Pass |

File: `checkout/test_views.py`. 11 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `CheckoutViewTests` | `test_order_is_created_from_the_bag` | Order is created from the bag | Test-first, cycle 10 | Pass |
| `CheckoutViewTests` | `test_sliced_and_message_are_copied_to_the_lines` | Sliced and message are copied to the lines | Test-first, cycle 10 | Pass |
| `CheckoutViewTests` | `test_missing_phone_number_shows_the_form_again` | Missing phone number shows the form again | Test-first, cycle 10 | Pass |
| `CheckoutViewTests` | `test_stripe_is_asked_for_the_bag_total_in_pence` | Stripe is asked for the bag total in pence | Test-first, cycle 10 | Pass |
| `CheckoutViewTests` | `test_empty_bag_redirects_to_products` | Empty bag redirects to products | Test-first, cycle 10 | Pass |
| `CheckoutSlotTests` | `test_open_slot_is_sent_to_stripe` | Open slot is sent to Stripe | Test-first, cycle 16 | Pass |
| `CheckoutSlotTests` | `test_full_slot_is_refused_before_payment` | Full slot is refused before payment | Test-first, cycle 16 | Pass |
| `CheckoutSlotTests` | `test_slot_too_soon_for_a_cake_is_refused` | Slot too soon for a cake is refused | Test-first, cycle 16 | Pass |
| `CheckoutSlotTests` | `test_no_slot_chosen_is_refused` | No slot chosen is refused | Test-first, cycle 16 | Pass |
| `CheckoutSlotTests` | `test_order_is_saved_with_its_slot` | Order is saved with its slot | Test-first, cycle 16 | Pass |
| `CheckoutSlotTests` | `test_checkout_page_lists_slots_without_sundays` | Checkout page lists slots without Sundays | Test-first, cycle 16 | Pass |

![Checkout tests passing](documentation/testing/automated/checkout-tests.png)

#### Collection slots

File: `collections_app/test_slots.py`. 23 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `CollectionSlotModelTests` | `test_str_shows_date_and_times` | `__str__` shows date and times | Test-first, cycle 12 | Pass |
| `CollectionSlotModelTests` | `test_capacity_defaults_to_4` | Capacity defaults to 4 | Test-first, cycle 12 | Pass |
| `CollectionSlotModelTests` | `test_capacity_must_be_at_least_1` | Capacity must be at least 1 | Test-first, cycle 12 | Pass |
| `CollectionSlotModelTests` | `test_end_time_must_be_after_start_time` | End time must be after start time | Test-first, cycle 12 | Pass |
| `CollectionSlotModelTests` | `test_sunday_slots_are_refused` | Sunday slots are refused | Test-first, cycle 12 | Pass |
| `CollectionSlotModelTests` | `test_two_slots_cannot_start_at_the_same_time` | Two slots cannot start at the same time | Test-first, cycle 12 | Pass |
| `SlotGeneratorTests` | `test_creates_5_slots_a_day_for_the_next_14_days` | Creates 5 slots a day for the next 14 days | Test-first, cycle 13 | Pass |
| `SlotGeneratorTests` | `test_no_slots_on_sundays` | No slots on Sundays | Test-first, cycle 13 | Pass |
| `SlotGeneratorTests` | `test_new_slots_have_capacity_4_and_are_active` | New slots have capacity 4 and are active | Test-first, cycle 13 | Pass |
| `SlotGeneratorTests` | `test_running_twice_creates_no_duplicates` | Running twice creates no duplicates | Test-first, cycle 13 | Pass |
| `SlotGeneratorTests` | `test_staff_changes_are_left_alone` | Staff changes are left alone | Test-first, cycle 13 | Pass |
| `LeadTimeTests` | `test_bread_ordered_before_6pm_can_be_collected_tomorrow` | Bread ordered before 6pm can be collected tomorrow | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_bread_ordered_at_6pm_waits_until_the_day_after` | Bread ordered at 6pm waits until the day after | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_cakes_need_48_hours_notice` | Cakes need 48 hours notice | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_cake_notice_ending_on_sunday_moves_to_monday` | Cake notice ending on Sunday moves to Monday | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_sunday_slots_are_never_offered` | Sunday slots are never offered | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_nothing_is_offered_more_than_14_days_ahead` | Nothing is offered more than 14 days ahead | Test-first, cycle 14 | Pass |
| `LeadTimeTests` | `test_deactivated_slots_are_not_offered` | Deactivated slots are not offered | Test-first, cycle 14 | Pass |
| `FullSlotTests` | `test_slot_with_room_can_be_booked` | Slot with room can be booked | Test-first, cycle 15 | Pass |
| `FullSlotTests` | `test_slot_at_capacity_is_full_and_cannot_be_booked` | Slot at capacity is full and cannot be booked | Test-first, cycle 15 | Pass |
| `FullSlotTests` | `test_cancelled_orders_free_their_place` | Cancelled orders free their place | Test-first, cycle 15 | Pass |
| `FullSlotTests` | `test_full_slot_is_still_listed_so_it_can_show_as_full` | Full slot is still listed so it can show as full | Test-first, cycle 15 | Pass |
| `FullSlotTests` | `test_slot_too_soon_for_a_cake_cannot_be_booked` | Slot too soon for a cake cannot be booked | Test-first, cycle 15 | Pass |

File: `collections_app/test_staff_slots.py`. 14 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `StaffSlotAccessTests` | `test_visitor_is_sent_to_log_in` | Visitor is sent to log in | Test-first, cycle 30 | Pass |
| `StaffSlotAccessTests` | `test_customer_gets_403` | Customer gets 403 | Test-first, cycle 30 | Pass |
| `StaffSlotAccessTests` | `test_staff_can_open_them` | Staff can open them | Test-first, cycle 30 | Pass |
| `AddAndEditSlotTests` | `test_staff_can_add_a_slot` | Staff can add a slot | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_sunday_slot_is_refused` | Sunday slot is refused | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_end_before_start_is_refused` | End before start is refused | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_two_slots_cannot_start_at_the_same_time` | Two slots cannot start at the same time | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_staff_can_change_the_capacity` | Staff can change the capacity | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_capacity_below_current_bookings_is_refused` | Capacity below current bookings is refused | Test-first, cycle 31 | Pass |
| `AddAndEditSlotTests` | `test_staff_can_deactivate_a_slot` | Staff can deactivate a slot | Test-first, cycle 31 | Pass |
| `DeleteSlotTests` | `test_delete_asks_for_confirmation_first` | Delete asks for confirmation first | Test-first, cycle 32 | Pass |
| `DeleteSlotTests` | `test_staff_can_delete_a_slot_with_no_orders` | Staff can delete a slot with no orders | Test-first, cycle 32 | Pass |
| `DeleteSlotTests` | `test_a_slot_with_orders_cannot_be_deleted` | A slot with orders cannot be deleted | Test-first, cycle 32 | Pass |
| `DeleteSlotTests` | `test_customer_cannot_delete_a_slot` | Customer cannot delete a slot | Test-first, cycle 32 | Pass |

![Collection slots tests passing](documentation/testing/automated/collections_app-tests.png)

#### Profiles

File: `profiles/test_order_changes.py`. 13 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ChangeSlotTests` | `test_slot_can_be_changed_before_the_cutoff` | Slot can be changed before the cutoff | Test-first, cycle 18 | Pass |
| `ChangeSlotTests` | `test_slot_cannot_be_changed_after_the_cutoff` | Slot cannot be changed after the cutoff | Test-first, cycle 18 | Pass |
| `ChangeSlotTests` | `test_full_slot_cannot_be_chosen` | Full slot cannot be chosen | Test-first, cycle 18 | Pass |
| `ChangeSlotTests` | `test_another_users_order_cannot_be_changed` | Another user's order cannot be changed | Test-first, cycle 18 | Pass |
| `CancelOrderTests` | `test_cancel_before_cutoff_refunds_and_cancels` | Cancel before cutoff refunds and cancels | Test-first, cycle 19 | Pass |
| `CancelOrderTests` | `test_cancel_after_cutoff_is_refused` | Cancel after cutoff is refused | Test-first, cycle 19 | Pass |
| `CancelOrderTests` | `test_failed_refund_leaves_the_order_paid` | Failed refund leaves the order paid | Test-first, cycle 19 | Pass |
| `CancelOrderTests` | `test_cancelling_frees_the_place_in_the_slot` | Cancelling frees the place in the slot | Test-first, cycle 19 | Pass |
| `CancelOrderTests` | `test_another_users_order_cannot_be_cancelled` | Another user's order cannot be cancelled | Test-first, cycle 19 | Pass |
| `CancelWelcomeCodeTests` | `test_cancelling_gives_the_welcome_code_back` | Cancelling gives the welcome code back | Test-first, cycle 40 | Pass |
| `CancelWelcomeCodeTests` | `test_failed_refund_keeps_the_code_used` | Failed refund keeps the code used | Passed when written (cycle 40) | Pass |
| `CancelEmailTests` | `test_cancelling_emails_the_customer` | Cancelling emails the customer | Test-first, cycle 41 | Pass |
| `CancelEmailTests` | `test_failed_refund_sends_no_email` | Failed refund sends no email | Passed when written (cycle 41) | Pass |

File: `profiles/test_views.py`. 4 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ProfileViewTests` | `test_profile_needs_login` | Profile needs login | Test-first, cycle 11 | Pass |
| `ProfileViewTests` | `test_profile_form_has_no_address_fields` | Profile form has no address fields | Test-first, cycle 11 | Pass |
| `ProfileViewTests` | `test_another_users_order_is_not_found` | Another user's order is not found | Test-first, cycle 11 | Pass |
| `ProfileViewTests` | `test_own_order_can_be_viewed` | Own order can be viewed | Test-first, cycle 11 | Pass |

![Profiles tests passing](documentation/testing/automated/profiles-tests.png)

#### Reviews

File: `reviews/test_reviews.py`. 24 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ReviewModelTests` | `test_str_shows_rating_product_and_customer` | `__str__` shows rating product and customer | Test-first, cycle 21 | Pass |
| `ReviewModelTests` | `test_rating_must_be_1_to_5` | Rating must be 1 to 5 | Test-first, cycle 21 | Pass |
| `ReviewModelTests` | `test_comment_is_required` | Comment is required | Test-first, cycle 21 | Pass |
| `ReviewModelTests` | `test_one_review_per_product_per_customer` | One review per product per customer | Test-first, cycle 21 | Pass |
| `HasBoughtTests` | `test_customer_with_a_paid_order_has_bought_it` | Customer with a paid order has bought it | Test-first, cycle 22 | Pass |
| `HasBoughtTests` | `test_customer_without_an_order_has_not` | Customer without an order has not | Test-first, cycle 22 | Pass |
| `HasBoughtTests` | `test_cancelled_order_does_not_count` | Cancelled order does not count | Test-first, cycle 22 | Pass |
| `HasBoughtTests` | `test_buying_a_different_product_does_not_count` | Buying a different product does not count | Test-first, cycle 22 | Pass |
| `HasBoughtTests` | `test_any_size_and_a_collected_order_count` | Any size and a collected order count | Test-first, cycle 22 | Pass |
| `HasBoughtTests` | `test_visitor_who_is_not_logged_in_has_not` | Visitor who is not logged in has not | Test-first, cycle 22 | Pass |
| `AddReviewTests` | `test_buyer_can_post_a_review` | Buyer can post a review | Test-first, cycle 23 | Pass |
| `AddReviewTests` | `test_customer_who_has_not_bought_it_gets_403` | Customer who has not bought it gets 403 | Test-first, cycle 23 | Pass |
| `AddReviewTests` | `test_visitor_is_sent_to_log_in` | Visitor is sent to log in | Test-first, cycle 23 | Pass |
| `AddReviewTests` | `test_second_review_of_the_same_product_is_refused` | Second review of the same product is refused | Test-first, cycle 23 | Pass |
| `AddReviewTests` | `test_review_without_a_rating_is_refused` | Review without a rating is refused | Test-first, cycle 23 | Pass |
| `EditAndDeleteReviewTests` | `test_author_can_edit_their_review` | Author can edit their review | Test-first, cycle 24 | Pass |
| `EditAndDeleteReviewTests` | `test_another_customer_cannot_edit_it` | Another customer cannot edit it | Test-first, cycle 24 | Pass |
| `EditAndDeleteReviewTests` | `test_delete_asks_for_confirmation_first` | Delete asks for confirmation first | Test-first, cycle 24 | Pass |
| `EditAndDeleteReviewTests` | `test_author_can_delete_their_review` | Author can delete their review | Test-first, cycle 24 | Pass |
| `EditAndDeleteReviewTests` | `test_another_customer_cannot_delete_it` | Another customer cannot delete it | Test-first, cycle 24 | Pass |
| `ProductPageReviewTests` | `test_average_rating_and_count_are_shown` | Average rating and count are shown | Test-first, cycle 25 | Pass |
| `ProductPageReviewTests` | `test_buyer_who_has_not_reviewed_sees_the_form` | Buyer who has not reviewed sees the form | Test-first, cycle 25 | Pass |
| `ProductPageReviewTests` | `test_customer_who_has_not_bought_it_cannot_review` | Customer who has not bought it cannot review | Test-first, cycle 25 | Pass |
| `ProductPageReviewTests` | `test_reviewer_sees_their_review_not_the_form` | Reviewer sees their review not the form | Test-first, cycle 25 | Pass |

![Reviews tests passing](documentation/testing/automated/reviews-tests.png)

#### Welcome code (discounts)

File: `discounts/test_discounts.py`. 17 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `DiscountCodeModelTests` | `test_str_shows_code_percent_and_customer` | `__str__` shows code percent and customer | Test-first, cycle 33 | Pass |
| `DiscountCodeModelTests` | `test_new_codes_are_10_percent_and_unused` | New codes are 10% and unused | Test-first, cycle 33 | Pass |
| `DiscountCodeModelTests` | `test_codes_must_be_unique` | Codes must be unique | Test-first, cycle 33 | Pass |
| `DiscountCodeModelTests` | `test_one_code_per_customer` | One code per customer | Test-first, cycle 33 | Pass |
| `WelcomeCodeTests` | `test_confirming_email_creates_a_welcome_code` | Confirming email creates a welcome code | Test-first, cycle 34 | Pass |
| `WelcomeCodeTests` | `test_welcome_email_contains_the_code` | Welcome email contains the code | Test-first, cycle 34 | Pass |
| `WelcomeCodeTests` | `test_confirming_again_does_not_create_a_second_code` | Confirming again does not create a second code | Test-first, cycle 34 | Pass |
| `WelcomeCodeTests` | `test_each_customer_gets_a_different_code` | Each customer gets a different code | Test-first, cycle 34 | Pass |
| `BagDiscountTests` | `test_own_code_takes_10_percent_off` | Own code takes 10% off | Test-first, cycle 35 | Pass |
| `BagDiscountTests` | `test_someone_elses_code_is_refused` | Someone else's code is refused | Test-first, cycle 35 | Pass |
| `BagDiscountTests` | `test_used_code_is_refused` | Used code is refused | Test-first, cycle 35 | Pass |
| `BagDiscountTests` | `test_visitor_cannot_use_a_code` | Visitor cannot use a code | Test-first, cycle 35 | Pass |
| `BagDiscountTests` | `test_code_can_be_removed` | Code can be removed | Test-first, cycle 35 | Pass |
| `CheckoutDiscountTests` | `test_order_gets_the_discount` | Order gets the discount | Test-first, cycle 36 | Pass |
| `CheckoutDiscountTests` | `test_the_order_uses_up_the_code` | The order uses up the code | Test-first, cycle 36 | Pass |
| `CheckoutDiscountTests` | `test_stripe_is_asked_for_the_discounted_total` | Stripe is asked for the discounted total | Passed when written (cycle 36) | Pass |
| `CheckoutDiscountTests` | `test_opening_checkout_does_not_use_up_the_code` | Opening checkout does not use up the code | Passed when written (cycle 36) | Pass |

![Welcome code (discounts) tests passing](documentation/testing/automated/discounts-tests.png)

#### Home and error pages

File: `home/test_error_pages.py`. 3 tests.

| Test class | Test | What it checks | How it was written | Result |
| --- | --- | --- | --- | --- |
| `ErrorPageTests` | `test_missing_page_uses_the_404_page` | Missing page uses the 404 page | Test-first, cycle 39 | Pass |
| `ErrorPageTests` | `test_404_page_links_back_home` | 404 page links back home | Test-first, cycle 39 | Pass |
| `ErrorPageTests` | `test_refused_page_uses_the_403_page` | Refused page uses the 403 page | Test-first, cycle 39 | Pass |

![Home and error pages tests passing](documentation/testing/automated/home-tests.png)

---

## User story testing

Every user story was tested by hand on the deployed site. Must Have and Should Have stories are listed, with the automated tests that also cover them.

| # | User story | Steps | Expected | Automated tests | Result | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| US01 | As a visitor, I want to see what the bakery sells and how collection works on the home page so that I understand what the site is for straight away. | Open the home page. Scroll through the hero, How it works, Bread, Cakes, Register and Visit us sections | Each section shows. "Show me how" scrolls to How it works. Bread and cake cards link to their product pages | - | Pass | [US01](documentation/testing/user-stories/us01-home.png) |
| US02 | As a visitor, I want to browse and filter breads and cakes so that I can find what I want quickly. | Use Bread, Cakes and All products in the menu. Sort by price and name. Search for "cake", "loaves" and "gateau" | Only the chosen category is shown. Sorting reorders the products. Searches find the expected products | Products search tests | Pass | [US02](documentation/testing/user-stories/us02-browse.png) |
| US03 | As a visitor, I want to see the price, sizes, allergens and reviews on a product page so that I can choose safely and with confidence. | Open Traditional Sourdough and Victoria Sponge | Price for each size, allergens, average rating and reviews are shown | Reviews product page tests | Pass | [US03](documentation/testing/user-stories/us03-product.png) |
| US04 | As a visitor, I want to choose a loaf size and sliced or unsliced, or a cake size and an iced message, so that I get exactly what I want. | Add a sliced half loaf. Add an 8 inch cake with the message "Happy Birthday" | Bag shows the size, "Sliced" and the message. Bread has no message box, cakes have no sliced option | Bag tests | Pass | [US04](documentation/testing/user-stories/us04-options.png) |
| US05 | As a visitor, I want to add, update and remove items in my bag so that I can adjust my order before paying. | Add items, change a quantity, set a quantity to 0, remove a line | Totals update each time, quantity 0 removes the line, Remove deletes only that line | Bag adjust and remove tests | Pass | [US05](documentation/testing/user-stories/us05-bag.png) |
| US06 | As a visitor, I want to choose a collection slot that respects lead times so that I know when to collect my order. | Go to checkout with bread only, then with a cake | No Sundays. Bread: tomorrow's slots offered before 6pm. Cake: nothing within 48 hours. Full slots shown as full and can't be chosen | Collection slot tests | Pass | [US06](documentation/testing/user-stories/us06a-slots.png)  [US06 2](documentation/testing/user-stories/us06b-slots.png)|
| US07 | As a visitor, I want to pay securely by card so that my order is confirmed. | Pay with `4242 4242 4242 4242` | Payment succeeds, success page shown, order appears in admin and Stripe | Checkout tests | Pass | [US07](documentation/testing/user-stories/us07-payment.png) |
| US08 | As a visitor, I want clear success or failure messages and a confirmation email so that I know where I stand. | Pay successfully, then try a declined card | Success toast and page, confirmation email with order and collection details. Declined card shows an error and no order is made | - | Pass | [US08](documentation/testing/user-stories/us08-messages.png) |
| US09 | As a visitor, I want to register and see why it's worth it so that I can decide to sign up. | Read the Register panel on the home page, then register | Benefits listed (saved details, order history, welcome code). Confirmation email arrives | - | Pass | [US09](documentation/testing/user-stories/us09a-register.png)  [US09 2](documentation/testing/user-stories/us09b-register.png)|
| US10 | As a visitor, I want to find the bakery's address, directions and opening hours so that I know where to collect my order. | Click Visit us in the menu | Scrolls to the address, opening hours and Google map with the bakery pin | - | Pass | [US10](documentation/testing/user-stories/us10-visit-us.png) |
| US11 | As a customer, I want to log in and out so that my details and orders stay private. | Log in, open My Profile, log out, try `/profile/` again | Profile shown when logged in. After logging out, `/profile/` sends you to log in | Profile tests | Pass | [US11](documentation/testing/user-stories/us11a-login.png)  [US11 2](documentation/testing/user-stories/us11b-login.png)|
| US12 | As a customer, I want to see my order history so that I can check past orders. | Open My Profile and click an order number | Orders listed with date, items and total. Order page shows the full details | Profile tests | Pass | [US12](documentation/testing/user-stories/us12-history.png) |
| US13 | As a customer, I want to change my collection slot before the cutoff so that I can fit collection around my plans. | Open a future order and pick another slot | Slot changes and a success message is shown. After the cutoff the form is not shown | Cutoff and change slot tests | Pass | [US13](documentation/testing/user-stories/us13-change-slot.png) |
| US14 | As a customer, I want to write a review of a product I've bought so that other customers can benefit from my experience. | As a buyer, open a product you've ordered and post a review | Review appears with its rating. A customer who hasn't bought it sees no form | Review tests | Pass | [US14](documentation/testing/user-stories/us14-review.png) |
| US15 | As a customer, I want to edit or delete my own review so that I can correct or withdraw it. | Edit your review, then delete it | Edit saves the change. Delete asks for confirmation, then removes it. No edit/delete buttons on other people's reviews | Review tests | Pass | [US15](documentation/testing/user-stories/us15a-edit-review.png)  [US15 2](documentation/testing/user-stories/us15b-edit-review.png)|
| US16 | As a staff member, I want to add, edit and delete products and their sizes so that the menu stays up to date. | Staff menu: add a product with two sizes, edit a price, delete a product never ordered | Each change shows on the site. An ordered product can't be deleted | Staff product tests | Pass | [US16](documentation/testing/user-stories/us16-staff-products.png) |
| US17 | As a staff member, I want to add, edit and delete collection slots so that bookings match what the kitchen can make. | Staff menu: Collection slots. Change a capacity, deactivate a slot, delete an extra slot | Changes saved. Capacity can't go below bookings. Slots with orders can't be deleted | Staff slot tests | Pass | [US17](documentation/testing/user-stories/us17-staff-slots.png) |
| US18 | As a visitor, I want a live price that includes the £2 message charge so that I'm not surprised at checkout. | On a cake page, change size and type a message | Price updates straight away and adds £2.00 when there's a message | Iced message tests | Pass | [US18](documentation/testing/user-stories/us18-live-price.png) |
| US19 | As a customer, I want a 10% welcome code after confirming my email so that my first order is cheaper. | Register a new account and click the confirmation link | Welcome email with a `WELCOME-` code. Code shown on My Profile | Welcome code tests | Pass | [US19](documentation/testing/user-stories/us19-welcome-code.png) |
| US20 | As a customer, I want to apply my code at checkout so that I get my discount. | Enter the code in the bag, go to checkout and pay | 10% off shown in the bag and checkout. Stripe charges the discounted total. Code marked used | Bag and checkout discount tests | Pass | [US20](documentation/testing/user-stories/us20-apply-code.png) |
| US21 | As a customer, I want to cancel my order before the cutoff and be refunded so that I'm not charged for bread I can't collect. | Cancel a future order and confirm | Status becomes Cancelled, refund shown in Stripe, place freed in the slot, cancellation email sent, and any welcome code can be used again | Cancel tests | Pass | [US21](documentation/testing/user-stories/us21-cancel.png) |
| US22 | As a customer, I want my contact details saved so that checkout is faster next time. | Tick "Save my details" at checkout, then start another order | Name and phone number filled in on the next checkout and shown on My Profile | Profile tests | Pass | [US22](documentation/testing/user-stories/us22-saved-details.png) |
| US23 | As a staff member, I want to see orders for each day and mark them Ready or Collected so that collections run smoothly. | Staff menu: Daily orders. Go to a day with orders. Mark one ready, then collected | Orders grouped by collection time, To bake list adds them up, status changes and buttons update | Daily orders tests | Pass | [US23](documentation/testing/user-stories/us23-daily-orders.png) |

---

## Manual feature testing

All manual tests were carried out on the deployed site, <https://loaf-of-life-1fd749852650.herokuapp.com>, with `DEBUG` off.

### Navigation, header and footer

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Logo | Click the logo from any page | Home page | Pass | [nav-01](documentation/testing/manual/nav-01-logo.png) |
| Main menu | Click Bread, Cakes, All products, Visit us | Correct page or section for each | Pass | [nav-02](documentation/testing/manual/nav-02-menu.png) |
| Mobile menu | At 375px wide, open the menu button | Menu opens and closes, all links work | Pass | [nav-03](documentation/testing/manual/nav-03-mobile.png) |
| Skip link | Press Tab on a fresh page, then Enter | "Skip to main content" appears and jumps to the content | Pass | [nav-04](documentation/testing/manual/nav-04-skip-link.png) |
| My account (visitor) | Open My account logged out | Register and Login | Pass | [nav-05](documentation/testing/manual/nav-05-account-visitor.png) |
| My account (customer) | Open My account logged in | My Profile and Logout, no Staff menu | Pass | [nav-06](documentation/testing/manual/nav-06-account-customer.png) |
| Staff menu | Log in as staff | Daily orders, Add a product, Edit products, Collection slots | Pass | [nav-07](documentation/testing/manual/nav-07-staff-menu.png) |
| Bag total | Add an item | Header bag count and total update | Pass | [nav-08](documentation/testing/manual/nav-08-bag-total.png) |
| Footer | Check footer links | Links work, external links open in a new tab | Pass | [nav-09](documentation/testing/manual/nav-09-footer.png) |

### Home page

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Hero | Open the home page | Hero image, heading and buttons display | Pass | [home-01](documentation/testing/manual/home-01-hero.png) |
| Show me how | Click "How collection works" | Scrolls to How it works | Pass | [home-02](documentation/testing/manual/home-02-how-it-works.png) |
| Featured products | Check the Bread and Cakes sections | 3 of each, linking to their product pages | Pass | [home-03](documentation/testing/manual/home-03-featured.png) |
| Register panel | Logged out, then logged in | Panel promises the 10% welcome code | Pass | [home-04](documentation/testing/manual/home-04-register.png) |
| Map | Scroll to Visit us | Map loads with the pin on the bakery | Pass | [home-05](documentation/testing/manual/home-05-map.png) |

### Products

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| All products | Open All products | 10 products with images and "from" prices | Pass | [prod-01](documentation/testing/manual/prod-01-all.png) |
| Category | Click Bread, then Cakes | 6 breads, then 4 cakes | Pass | [prod-02](documentation/testing/manual/prod-02-category.png) |
| Sorting | Sort by price low to high, then name | Order changes correctly | Pass | [prod-03](documentation/testing/manual/prod-03-sort.png) |
| Search | Search "cake", "loaves", "gateau", "rye" | Expected products for each | Pass | [prod-04](documentation/testing/manual/prod-04-search.png) |
| No results | Search "pizza" | Friendly "no products" message | Pass | [prod-05](documentation/testing/manual/prod-05-no-results.png) |
| Empty search | Search with nothing typed | Error message, all products shown | Pass | [prod-06](documentation/testing/manual/prod-06-empty-search.png) |
| Product page | Open a bread and a cake | Sizes, prices, allergens, reviews | Pass | [prod-07](documentation/testing/manual/prod-07-detail.png) |
| Missing image | View a product with no image | Placeholder image shown | Pass | [prod-08](documentation/testing/manual/prod-08-no-image.png) |
| Missing product | Visit `/products/999/` | 404 page | Pass | [prod-09](documentation/testing/manual/prod-09-404.png) |

### Bag

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Add bread | Add a sliced Full loaf | Toast and bag line show "Sliced" | Pass | [bag-01](documentation/testing/manual/bag-01-add-bread.png) |
| Add cake with message | Add a 6 inch cake with "Happy Birthday" | Line shows the message and +£2.00 | Pass | [bag-02](documentation/testing/manual/bag-02-add-cake.png) |
| Message too long | Type 31 characters | Box stops at 30 characters | Pass | [bag-03](documentation/testing/manual/bag-03-message-limit.png) |
| Separate lines | Add the same loaf sliced and unsliced | Two lines | Pass | [bag-04](documentation/testing/manual/bag-04-separate-lines.png) |
| Update quantity | Change a quantity and click Update | Line and totals update | Pass | [bag-05](documentation/testing/manual/bag-05-update.png) |
| Remove | Click Remove on one line | Only that line removed | Pass | [bag-06](documentation/testing/manual/bag-06-remove.png) |
| 7 of one item | Try to add a 7th | Quantity stays at 6 | Pass | [bag-07](documentation/testing/manual/bag-07-limit-item.png) |
| 3rd cake | Try to add a third cake | Error message | Pass | [bag-08](documentation/testing/manual/bag-08-limit-cakes.png) |
| 13th item | Try to go over 12 items | Error message | Pass | [bag-09](documentation/testing/manual/bag-09-limit-order.png) |
| Empty bag | Open the bag with nothing in it | Message and link back to products | Pass | [bag-10](documentation/testing/manual/bag-10-empty.png) |
| Mobile bag | Open the bag at 375px | Lines and totals readable, buttons usable | Pass | [bag-11](documentation/testing/manual/bag-11-mobile.png) |

### Checkout and collection

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Summary | Open checkout | Items, message charges and total match the bag | Pass | [chk-01](documentation/testing/manual/chk-01-summary.png) |
| Slots by day | Open the Collection list | Slots grouped by day, no Sundays, within 14 days | Pass | [chk-02](documentation/testing/manual/chk-02-slots.png) |
| Bread lead time | Bread only, after 6pm | Slots offered for day after tomorrow | Pass | [chk-03](documentation/testing/manual/chk-03-bread-lead.png) |
| Cake lead time | Add a cake | Nothing within 48 hours offered | Pass | [chk-04](documentation/testing/manual/chk-04-cake-lead.png) |
| Full slot | Fill a slot (capacity 1 in staff page), try to choose it | Shown as full, can't be chosen | Pass | [chk-05](documentation/testing/manual/chk-05-full-slot.png) |
| Required fields | Submit with the name or phone empty | Form errors, no payment taken | Pass | [chk-06](documentation/testing/manual/chk-06-required.png) |
| Prefill | Logged in with saved details | Name, email and phone filled in | Pass | [chk-07](documentation/testing/manual/chk-07-prefill.png) |
| Overlay | Click Complete order | Brown overlay and gold spinner while paying | Pass | [chk-08](documentation/testing/manual/chk-08-overlay.png) |
| Success page | After paying | Order number, items, collection time, total | Pass | [chk-09](documentation/testing/manual/chk-09-success.png) |
| Bag emptied | After paying | Bag is empty | Pass | [chk-10](documentation/testing/manual/chk-10-bag-empty.png) |
| Empty bag checkout | Visit `/checkout/` with an empty bag | Sent to products with a message | Pass | [chk-11](documentation/testing/manual/chk-11-empty.png) |

### Accounts (allauth)

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Register | Sign up with a new email | "Verify your email" page, email sent | Pass | [acc-01](documentation/testing/manual/acc-01-register.png) |
| Unconfirmed login | Try to log in before confirming | Asked to confirm the email first | Pass | [acc-02](documentation/testing/manual/acc-02-unconfirmed.png) |
| Confirm | Click the email link and confirm | Success message, welcome email arrives | Pass | [acc-03](documentation/testing/manual/acc-03-confirm.png) |
| Login | Log in with username or email | Logged in, success toast | Pass | [acc-04](documentation/testing/manual/acc-04-login.png) |
| Wrong password | Log in with a wrong password | Error, not logged in | Pass | [acc-05](documentation/testing/manual/acc-05-wrong-password.png) |
| Logout | Log out and confirm | Logged out, toast | Pass | [acc-06](documentation/testing/manual/acc-06-logout.png) |
| Password reset | Use Forgot password | Reset email arrives, new password works | Pass | [acc-07](documentation/testing/manual/acc-07-reset.png) |

### Profile and orders

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Update details | Change the phone number and save | Success toast, new number kept | Pass | [pro-01](documentation/testing/manual/pro-01-update.png) |
| Order history | Open My Profile | All your orders, newest first | Pass | [pro-02](documentation/testing/manual/pro-02-history.png) |
| Order page | Click an order number | Items, collection time, status, total | Pass | [pro-03](documentation/testing/manual/pro-03-order.png) |
| Change slot | Choose another slot before the cutoff | Slot changed, toast | Pass | [pro-04](documentation/testing/manual/pro-04-change-slot.png) |
| After cutoff | Open an order past its cutoff | No change or cancel options, explanation shown | Pass | [pro-05](documentation/testing/manual/pro-05-after-cutoff.png) |
| Cancel | Cancel and confirm | Cancelled, refund in Stripe, toast, cancellation email | Pass | [pro-06](documentation/testing/manual/pro-06-cancel.png) |
| Welcome code card | View the profile with an unused, then used code | Shows the code, then the order it was used on | Pass | [pro-07](documentation/testing/manual/pro-07-code-card.png) |

### Reviews

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Visitor | View reviews logged out | Reviews shown, no form, prompt to log in | Pass | [rev-01](documentation/testing/manual/rev-01-visitor.png) |
| Not bought | Logged in, product not ordered | No form, explanation shown | Pass | [rev-02](documentation/testing/manual/rev-02-not-bought.png) |
| Post | Buyer posts a 4 star review | Review shown, average updated | Pass | [rev-03](documentation/testing/manual/rev-03-post.png) |
| No rating | Submit without choosing stars | Error, review not saved | Pass | [rev-04](documentation/testing/manual/rev-04-no-rating.png) |
| Second review | Look at the product again | Your review shown instead of the form | Pass | [rev-05](documentation/testing/manual/rev-05-one-review.png) |
| Edit | Edit the review | Changes saved | Pass | [rev-06](documentation/testing/manual/rev-06-edit.png) |
| Delete | Delete, then confirm | Confirmation page, then review removed | Pass | [rev-07](documentation/testing/manual/rev-07-delete.png) |

### Welcome code

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Email | Confirm a new account | Welcome email with a `WELCOME-` code | Pass | [code-01](documentation/testing/manual/code-01-email.png) |
| Apply | Enter the code in the bag in lower case | 10% discount applied, subtotal and discount lines shown | Pass | [code-02](documentation/testing/manual/code-02-apply.png) |
| Wrong code | Enter `WELCOME-000000` | "That code isn't valid" message | Pass | [code-03](documentation/testing/manual/code-03-wrong.png) |
| Visitor | Bag while logged out | "Log in to use your welcome code" | Pass | [code-04](documentation/testing/manual/code-04-visitor.png) |
| Remove | Click Remove code | Full price shown again | Pass | [code-05](documentation/testing/manual/code-05-remove.png) |
| Checkout | Pay with the code applied | Discount on checkout, success page and email. Stripe shows the discounted amount | Pass | [code-06](documentation/testing/manual/code-06-checkout.png) |
| Used | Try the code on a second order | Refused | Pass | [code-07](documentation/testing/manual/code-07-used.png) |
| Cancelled order | Cancel an order that used the code, then apply the code to a new order | Toast says the code can be used again. Code accepted on the new order | Pass | [code-08](documentation/testing/manual/code-08-cancel-returns-code.png) |

### Staff: products

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Add | Add a product with an image and two sizes | Product page shows both sizes and the image | Pass | [sp-01](documentation/testing/manual/sp-01-add.png) |
| No size | Try to save with no sizes | Error, nothing saved | Pass | [sp-02](documentation/testing/manual/sp-02-no-size.png) |
| Same size twice | Two Full loaf rows | Error | Pass | [sp-03](documentation/testing/manual/sp-03-duplicate.png) |
| Image reminder | Cause a form error after choosing an image | Reminder to choose the image again | Pass | [sp-04](documentation/testing/manual/sp-04-image.png) |
| Edit | Change a price | New price on the product page | Pass | [sp-05](documentation/testing/manual/sp-05-edit.png) |
| Ordered size | Try to remove a size that has been ordered | Refused with a message | Pass | [sp-06](documentation/testing/manual/sp-06-ordered-size.png) |
| Delete | Delete a product never ordered | Confirmation page, then removed | Pass | [sp-07](documentation/testing/manual/sp-07-delete.png) |
| Ordered product | Try to delete an ordered product | Refused with a message | Pass | [sp-08](documentation/testing/manual/sp-08-ordered-product.png) |

### Staff: collection slots

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| List | Open Collection slots | Slots in date and time order with bookings | Pass | [ss-01](documentation/testing/manual/ss-01-list.png) |
| Edit capacity | Change a capacity | Saved, toast | Pass | [ss-02](documentation/testing/manual/ss-02-capacity.png) |
| Below bookings | Set capacity below current bookings | Error | Pass | [ss-03](documentation/testing/manual/ss-03-below-bookings.png) |
| Deactivate | Untick Active | Slot no longer offered at checkout | Pass | [ss-04](documentation/testing/manual/ss-04-deactivate.png) |
| Sunday | Set the date to a Sunday | Error | Pass | [ss-05](documentation/testing/manual/ss-05-sunday.png) |
| Clash | Same date and start as another slot | One error message | Pass | [ss-06](documentation/testing/manual/ss-06-clash.png) |
| Delete extra slot | Delete an extra slot with no orders | Confirmation, then removed | Pass | [ss-07](documentation/testing/manual/ss-07-delete.png) |


### Staff: daily orders

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Today | Open Daily orders | Today's date, orders or "No orders" message | Pass | [do-01](documentation/testing/manual/do-01-today.png) |
| Day with orders | Go to a day with 4 orders | Grouped by collection time, sliced and messages shown | Pass | [do-02](documentation/testing/manual/do-02-orders.png) |
| To bake | Same day | Totals add up across orders | Pass | [do-03](documentation/testing/manual/do-03-to-bake.png) |
| Navigation | Previous, Next, Today, date picker | Correct day each time | Pass | [do-04](documentation/testing/manual/do-04-navigation.png) |
| Ready and collected | Mark ready, then collected | Status and buttons change, toast | Pass | [do-05](documentation/testing/manual/do-05-status.png) |
| Undo | Mark ready, then Undo ready | Back to Paid | Pass | [do-06](documentation/testing/manual/do-06-undo.png) |
| Cancelled | Cancel an order as the customer | Disappears from the list and totals | Pass | [do-07](documentation/testing/manual/do-07-cancelled.png) |

### Error pages

| Test | Steps | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| 404 | Visit `/no-such-page/` | Custom 404 page with header, footer and links | Pass | [err-01](documentation/testing/manual/err-01-404.png) |
| 403 | As a customer, visit `/staff/orders/` | Custom 403 page | Pass | [err-02](documentation/testing/manual/err-02-403.png) |
| 500 | Not triggered on purpose on the live site | `templates/500.html` is used by Django's standard handler when `DEBUG` is off | Not tested | - |

---

## Permissions and security testing

Each URL was tried directly in the address bar as a visitor, a customer and a staff member, with `DEBUG` off on Heroku.

| URL | Visitor | Customer | Staff | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| `/profile/` | Sent to log in | Own profile | Own profile | Pass | [sec-01](documentation/testing/security/sec-01-profile.png) |
| `/profile/order_history/<another customer's order>/` | Sent to log in | 404 | 404 | Pass | [sec-02](documentation/testing/security/sec-02-other-order.png) |
| `/products/add/` | Sent to log in | 403 | Form | Pass | [sec-03](documentation/testing/security/sec-03-add-product.png) |
| `/products/edit/<id>/` | Sent to log in | 403 | Form | Pass | [sec-04](documentation/testing/security/sec-04-edit-product.png) |
| `/products/delete/<id>/` | Sent to log in | 403 | Confirmation | Pass | [sec-05](documentation/testing/security/sec-05-delete-product.png) |
| `/staff/slots/` | Sent to log in | 403 | Slots page | Pass | [sec-06](documentation/testing/security/sec-06-slots.png) |
| `/staff/orders/` | Sent to log in | 403 | Daily orders | Pass | [sec-07](documentation/testing/security/sec-07-orders.png) |
| Edit or delete another customer's review | Sent to log in | 403 | 403 | Pass | [sec-08](documentation/testing/security/sec-08-review.png) |
| `/admin/` | Admin login | Admin login refused | Superuser only | Pass | [sec-09](documentation/testing/security/sec-09-admin.png) |


---

## Stripe payment testing

Stripe test mode was used throughout. No real cards were used.

| Test | Card | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Successful payment | `4242 4242 4242 4242` | Payment succeeds, order created, email sent | Pass | [stripe-01](documentation/testing/stripe/stripe-01-success.png) |
| Card needing authentication | `4000 0025 0000 3155` | Authentication pop-up. Completing it pays, failing it shows an error | Pass | [stripe-02](documentation/testing/stripe/stripe-02-3ds.png) |
| Declined card | `4000 0000 0000 0002` | "Your card was declined", no order | Pass | [stripe-03](documentation/testing/stripe/stripe-03-declined.png) |
| Insufficient funds | `4000 0000 0000 9995` | Error shown, no order | Pass | [stripe-04](documentation/testing/stripe/stripe-04-funds.png) |
| Amount | Any order | Stripe dashboard amount matches the order's grand total, discount included | Pass | [stripe-05](documentation/testing/stripe/stripe-05-amount.png) |
| Metadata | Open the payment in Stripe | Metadata shows the bag, username, slot and discount code | Pass | [stripe-06](documentation/testing/stripe/stripe-06-metadata.png) |
| Webhook succeeded | Stripe dashboard, Webhooks | `payment_intent.succeeded` returned 200 | Pass | [stripe-07](documentation/testing/stripe/stripe-07-webhook.png) |
| Webhook creates a missing order | Delete an order in admin, then resend the event from Stripe | Order created again with its slot, lines and discount | Pass | [stripe-08](documentation/testing/stripe/stripe-08-webhook-order.png) |
| Refund | Cancel an order before the cutoff | Refund listed against the payment in Stripe | Pass | [stripe-09](documentation/testing/stripe/stripe-09-refund.png) |

---

## Email testing

| Email | Trigger | Expected | Result | Evidence |
| --- | --- | --- | --- | --- |
| Confirm your email | Register | Arrives with a working confirmation link | Pass | [email-01](documentation/testing/email/email-01-confirm.png) |
| Welcome code | Confirm the email | Contains the `WELCOME-` code | Pass | [email-02](documentation/testing/email/email-02-welcome.png) |
| Order confirmation | Pay for an order | Order number, items, messages, collection time, discount and total, laid out on separate lines | Pass | [email-03](documentation/testing/email/email-03-order.png) |
| Password reset | Forgot password | Arrives with a working reset link | Pass | [email-04](documentation/testing/email/email-04-reset.png) |
| Order cancelled | Cancel an order before the cutoff | Subject "Loaf of Life order cancelled: …", refund amount, and a line about the welcome code if one was used | Pass | [email-05](documentation/testing/email/email-05-cancel.png) |

---

## Validator testing

### HTML

Django templates can't be validated directly, so each page was opened on the deployed site, the page source (Ctrl+U) copied, and pasted into the [W3C Markup Validator](https://validator.w3.org/#validate_by_input). Pages that need a login can only be checked this way.

| Page | URL | Result | Evidence |
| --- | --- | --- | --- |
| Home | `/` | Pass | [html-01](documentation/testing/validators/html-01-home.png) |
| All products | `/products/` | Pass | [html-02](documentation/testing/validators/html-02-products.png) |
| Product (bread) | `/products/2/` | Pass | [html-03](documentation/testing/validators/html-03-bread.png) |
| Product (cake, with reviews) | `/products/7/` | Pass | [html-04](documentation/testing/validators/html-04-cake.png) |
| Bag (with items) | `/bag/` | Pass | [html-05](documentation/testing/validators/html-05-bag.png) |
| Checkout | `/checkout/` | Pass | [html-06](documentation/testing/validators/html-06-checkout.png) |
| Checkout success | After an order | Pass | [html-07](documentation/testing/validators/html-07-success.png) |
| My Profile | `/profile/` | Pass | [html-08](documentation/testing/validators/html-08-profile.png) |
| Order page | From My Profile | Pass | [html-09](documentation/testing/validators/html-09-order.png) |
| Edit review | From a product page | Pass | [html-10](documentation/testing/validators/html-10-edit-review.png) |
| Delete review | From a product page | Pass | [html-11](documentation/testing/validators/html-11-delete-review.png) |
| Sign up | `/accounts/signup/` | Pass | [html-12](documentation/testing/validators/html-12-signup.png) |
| Log in | `/accounts/login/` | Pass | [html-13](documentation/testing/validators/html-13-login.png) |
| Log out | `/accounts/logout/` | Pass | [html-14](documentation/testing/validators/html-14-logout.png) |
| Add product | `/products/add/` | Pass | [html-15](documentation/testing/validators/html-15-add-product.png) |
| Edit product | `/products/edit/2/` | Pass | [html-16](documentation/testing/validators/html-16-edit-product.png) |
| Delete product | From the edit page | Pass | [html-17](documentation/testing/validators/html-17-delete-product.png) |
| Collection slots | `/staff/slots/` | Pass | [html-18](documentation/testing/validators/html-18-slots.png) |
| Delete slot | From the slots page | Pass | [html-19](documentation/testing/validators/html-19-delete-slot.png) |
| Daily orders | `/staff/orders/` | Pass | [html-20](documentation/testing/validators/html-20-orders.png) |
| 403 | As a customer, `/staff/orders/` | Pass | [html-21](documentation/testing/validators/html-21-403.png) |
| 404 | `/no-such-page/` | Pass | [html-22](documentation/testing/validators/html-22-404.png) |

### CSS

Checked with the [W3C CSS Validator (Jigsaw)](https://jigsaw.w3.org/css-validator/#validate_by_input) by pasting each file.

| File | Result | Evidence |
| --- | --- | --- |
| `static/css/base.css` | Pass | [css-01](documentation/testing/validators/css-01-base.png) |
| `home/static/home/css/home.css` | Pass | [css-02](documentation/testing/validators/css-02-home.png) |
| `checkout/static/checkout/css/checkout.css` | Pass | [css-03](documentation/testing/validators/css-03-checkout.png) |
| `profiles/static/profiles/css/profile.css` | Pass | [css-04](documentation/testing/validators/css-04-profile.png) |

### JavaScript

Checked with [JSHint](https://jshint.com/), with `/* jshint esversion: 11, jquery: true */` at the top. For the scripts inside templates, only the JavaScript between the `<script>` tags was pasted in.

| File | Result | Evidence |
| --- | --- | --- |
| `checkout/static/checkout/js/stripe_elements.js` | Pass | [js-01](documentation/testing/validators/js-01-stripe.png) |
| `products/templates/products/includes/quantity_input_script.html` | Pass | [js-02](documentation/testing/validators/js-02-quantity.png) |
| `products/templates/products/product_detail.html` (live price script) | Pass | [js-03](documentation/testing/validators/js-03-live-price.png) |
| `templates/base.html` (toast script) | Pass | [js-04](documentation/testing/validators/js-04-toasts.png) |

`stripe_elements.js` declares `/* global Stripe */`, because `Stripe` comes from Stripe's own script loaded in `base.html`.

### Python

The whole project was checked with [flake8](https://flake8.pycqa.org/), leaving out Django's generated migrations, the virtual environment, `node_modules` and `env.py`:

```
python -m flake8 --exclude .venv,.vscode,migrations,node_modules,env.py
```

The first run reported 42 warnings in the project's own files: unused imports in Django's empty starter files, long lines, missing blank lines and newlines, and unused variables in `checkout/webhooks.py`. The starter files were deleted, the two deliberate imports (`env` in settings and the checkout signals) were marked `# noqa: F401`, and everything else was fixed in [`633733d`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/633733d). The final run reports no warnings, and all tests still pass.

![flake8 with no warnings](documentation/testing/validators/py-00-flake8.png)

---

## Lighthouse and accessibility

Lighthouse was run in Chrome DevTools in an Incognito window, so browser extensions didn't affect the scores.

| Page | Device | Performance | Accessibility | Best practices | SEO | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| Home | Desktop | 90 | 100 | 100 | 91 | [lh-01](documentation/testing/lighthouse/lh-01-home-desktop.png) |
| Home | Mobile | 67 | 100 | 100 | 91 | [lh-02](documentation/testing/lighthouse/lh-02-home-mobile.png) |
| All products | Desktop | 85 | 95 | 100 | 82 | [lh-03](documentation/testing/lighthouse/lh-03-products-desktop.png) |
| All products | Mobile | 63 | 93 | 100 | 82 | [lh-04](documentation/testing/lighthouse/lh-04-products-mobile.png) |
| Product | Desktop | 92 | 100 | 100 | 91 | [lh-05](documentation/testing/lighthouse/lh-05-product-desktop.png) |
| Product | Mobile | 70 | 100 | 100 | 91 | [lh-06](documentation/testing/lighthouse/lh-06-product-mobile.png) |
| Bag | Desktop | 92 | 97 | 100 | 91 | [lh-07](documentation/testing/lighthouse/lh-07-bag-desktop.png) |
| Checkout | Desktop | 57 | 97 | 100 | 91 | [lh-08](documentation/testing/lighthouse/lh-08-checkout-desktop.png) |
| My Profile | Desktop | 80 | 100 | 100 | 90 | [lh-09](documentation/testing/lighthouse/lh-09-profile-desktop.png) |

Performance is lower on mobile and on checkout because of third-party scripts (Stripe.js, Bootstrap, jQuery and Font Awesome from CDNs), images served from S3, and the Heroku dyno waking up. Accessibility and best practices score 93–100 on every page.

---

## Responsiveness and browsers

Pages were checked with Chrome DevTools device mode at the widths below. Expected at every width: no sideways scrolling, readable text, buttons large enough to tap, and the header menu collapses below 992px.

| Width | Device | Result | Evidence |
| --- | --- | --- | --- |
| 375px | iPhone SE | Pass | [resp-01](documentation/testing/responsive/resp-01-375.png) |
| 768px | iPad | Pass | [resp-02](documentation/testing/responsive/resp-02-768.png) |
| 1440px | Desktop | Pass | [resp-03](documentation/testing/responsive/resp-03-1440.png) |

| Browser | Result |
| --- | --- |
| Google Chrome | Pass |
| Microsoft Edge | Pass |
| Mozilla Firefox | Pass |


---

## Bugs

### Fixed bugs

| Bug | Cause | Fix |
| --- | --- | --- |
| `node_modules` was committed to GitHub | ESLint was installed before `node_modules` was added to `.gitignore` | Added it to `.gitignore` and stopped tracking the folder. Heroku set to the Python buildpack only, because `package.json` made it try Node too |
| The first `migrate` on Heroku failed with `relation "products_product" does not exist` | The `products` app had no `migrations` folder, so Django never created the products tables. SQLite locally didn't report the missing table, but Postgres on Heroku did | Added `products/migrations/__init__.py` and created the products migration |
| `makemigrations products` failed with `PermissionError` | `__init__.py` had been created as a folder instead of a file | Deleted the folder and created an empty `__init__.py` file |
| `makemigrations` then failed with a lazy reference error | The checkout migration had been made while products had no migrations | Deleted `checkout/migrations/0001_initial.py`, remade the products and checkout migrations together and reset the local database |
| `ModuleNotFoundError` when running the server | The virtual environment wasn't activated in Git Bash | `source .venv/Scripts/activate` before each session |
| Server wouldn't start after adding `collections_app` | A missing comma in `INSTALLED_APPS` joined two app names into `'collections_appcrispy_forms'` | Added the comma |
| Template errors, broken toasts and a broken confirmation email after saving | VS Code's formatter split Django `{% %}` tags across lines, which Django can't read | Put each tag back on one line and turned off format on save for HTML in `.vscode/settings.json` |
| Success page Collection row inside the Status row | A `</div>` in the wrong place | Moved the closing tag |
| Searching "cake" didn't find Victoria Sponge | Search only checked names and descriptions | Search the category name too (test-first, cycle 20) |
| "loaf" and "loaves" didn't find Traditional Sourdough | Neither word is in its name or description | Search aliases map "loaf", "loaves" and "breads" to "bread" |
| Order page buttons misaligned | Cancel and Back buttons in different containers | Put them in one row |
| Payment overlay and card field were Boutique Ado blue | Colours copied from Boutique Ado | Changed to the Loaf of Life palette |
| Star rating radios crowded and Bootstrap blue | Default Bootstrap form styles | Spacing added and `accent-color` set to the site colours |
| 500 error on product pages on Heroku after adding reviews | The reviews migration hadn't been run on Heroku | `heroku run python manage.py migrate -a loaf-of-life` |
| `NameError` for `variant_formset` and `transaction` | Missing imports in `products/views.py` | Added the imports |
| `NameError` for `login_required` | The import was removed from `decorators.py` by mistake when tidying | Put the import back |
| Broken placeholder image | Templates pointed to `noimage.png` but the file is `noimage.webp` | Updated the six templates |
| Product image lost after a form error | Browsers clear file inputs when the page reloads | Reminder message asks staff to choose the image again |
| 500 error when the staff user logged in | The staff user was made in admin, so allauth had no verified email address for it | Added a verified, primary email address in admin |
| Blue focus border on buttons | Bootstrap's default focus style | Replaced with outlines in the site colours |
| Staff slots page not in date order | Django drops `Meta.ordering` when a query uses `annotate` | Added an explicit `order_by('date', 'start_time')` |
| Clash message shown twice when adding a slot | Django 3.2 already checks the `UniqueConstraint` in the form, and the form checked it again | Removed the form's own check |
| Deleted standard slots came back | The slot generator recreates any missing standard slot | Delete is only offered for extra slots. Standard slots are deactivated instead |
| Error page headings hidden under the header | The error pages had no `page_header` block to make space below the fixed header | Added the `page_header` block |
| 4 staff product tests failed after the flake8 clean-up | A trailing comma turned the image widget's `template_name` into a tuple when the long line was wrapped | Removed the comma. The full test suite caught it before deployment |
| A welcome code used on an order that was later cancelled couldn't be used again | Cancelling refunded the payment but left the code marked as used | Test-first (cycle 40): a cancellation with a successful refund now gives the code back, and the toast says so |
| No email when an order was cancelled | Found in manual testing: cancelling only showed a message on screen, so customers had no record of the refund | Test-first (cycle 41): customers are now emailed when an order is cancelled and refunded |
| W3C validator error: `aria-labelledby` not allowed on the dropdown menu `div` | Markup copied from Bootstrap 4's examples, which the current validator no longer accepts on a plain `div` | Removed it from the Staff and My account dropdowns, because the toggle links already have `aria-haspopup` and `aria-expanded`. Added `role="dialog"` to the cancel order pop-up so its label is valid ([`2ec789a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/2ec789a)) |
| Validator warning: the `type` attribute is unnecessary for JavaScript | Boutique Ado templates use `<script type="text/javascript">` | Removed the attribute from all six scripts ([`2ec789a`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/2ec789a)) |
| Validator warning: no heading has a computed level of 1 | Page titles copied from Boutique Ado used `h2`, so most pages had no `h1` | All 29 page titles changed to `h1`, with Bootstrap's `h2` class so they keep their size ([`107ef1d`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/107ef1d)) |
| Payment spinner half its usual size | The spinner was changed from `h1` to `div` so checkout had only one `h1`. Its `fa-3x` icon is sized relative to the text around it, so it shrank, and a missing space (`h1text-light`) stopped the `h1` class fixing it | Added Bootstrap's `h1` class to the `div` and the missing space ([`12eec85`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/12eec85), [`17d41e0`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/17d41e0)) |
| Validator error: heading levels skipped (`h1` followed by `h3`) | Making page titles `h1` left sub-headings two levels below them | Sub-headings moved up one level, keeping their size classes, on the products, profile, order, success, slots and daily orders pages. The bag total changed from `h4` to a paragraph, because it isn't a heading ([`e20919f`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/e20919f)) |
| Validator error: duplicate ID `discount-code-` on the bag page | The bag total is included twice (mobile and desktop) without the prefix that makes the welcome code box IDs different | Passed `prefix="m"` and `prefix="d"` to the two includes ([`f30f509`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/f30f509)) |
| Validator error: no space between attributes on the order page | A missing space between `role="dialog"` and `aria-labelledby` on the cancel pop-up | Added the space ([`49c5d9e`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/49c5d9e)) |
| Validator errors on Add and Edit product: duplicate `id`, `<p>` inside `<strong>`, and an image without `alt` | The image widget template from Boutique Ado set its own `id` as well as Django's, and wrapped a paragraph in `strong` | Removed the extra ID (the scripts now use `#id_image`), made the paragraph bold with a class, and added `alt` text to the current image ([`7844c48`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/7844c48)) |
| JSHint: missing semicolon and `Stripe` undefined in `stripe_elements.js` | A missing `;` after the `.fail()` call. `Stripe` comes from Stripe's own script, which JSHint can't see | Added the semicolon and declared `/* global Stripe */` with the JSHint settings at the top of the file ([`dc711cf`](https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery/commit/dc711cf)) |

### Unfixed bugs

None known.
