# Loaf of Life Artisanal Bakery

## Introduction

Loaf of Life is a full-stack e-commerce web application for a fictional artisan bakery. Customers order fresh loaves and celebration cakes online, pay securely by card and collect their order from the bakery in a booked collection slot. Registered customers get a 10% welcome discount, can change or cancel an order before the cutoff and can review products they have bought. Staff manage products, collection slots and the day's orders.

The project is built with Django, a relational Postgres database, HTML/CSS with Bootstrap 4, JavaScript, Stripe payments and AWS S3 for static and media files, and is deployed on Heroku. Secrets are kept out of version control.

**Hero Image**

![Hero Image](assets/loaf-of-life-hero-image.png)

**Live Site:**

[ Loaf of Life ](https://loaf-of-life-1fd749852650.herokuapp.com/)

## Contents

* [Project Description](#project-description)
* [UX Design - The 5 Planes](#ux-design---the-5-planes)
  * [1. Strategy (Project Goals)](#1-strategy-project-goals)
  * [2. Scope (Features)](#2-scope-features)
  * [3. Structure (Information Architecture)](#3-structure-information-architecture)
  * [4. Skeleton (Wireframes)](#4-skeleton-wireframes)
  * [5. Surface (Look & Feel)](#5-surface-look--feel)
* [User Stories](#user-stories)
* [Features](#features)
* [Business Rules](#business-rules)
* [Entity Relationship Diagram](#entity-relationship-diagram)
* [Data Schema](#data-schema)
* [E-commerce and Payments](#e-commerce-and-payments)
* [Security](#security)
* [Technologies Used](#technologies-used)
* [Code and Media Attribution](#code-and-media-attribution)
* [Deployment](#deployment)
* [Testing](#testing)
* [Future Features](#future-features)


## Project Description

Loaf of Life is designed for local customers who want fresh bread or a custom celebration cake without queuing or finding their favourite loaf sold out. Because every order is paid for before it is baked, the bakery bakes only what has been ordered, which reduces waste, and collection slots with a set capacity keep the number of orders in line with what the kitchen can produce.

Key Features:

* Browse, filter, sort and search breads and celebration cakes
* Product options: half or full loaf, sliced or unsliced; 6 or 8 inch cakes with an optional iced message of up to 30 characters (+£2.00)
* Live price on the product page that matches the price worked out on the server
* Shopping bag with order limits (6 of any product, 2 cakes and 12 items per order)
* Collection slot booking that respects lead times, capacity, Sunday closing and a 14-day booking window
* Secure card payment with Stripe, including webhooks so an order is saved even if the browser closes
* Confirmation page and confirmation email showing the collection slot
* Registration with email confirmation and a single-use 10% welcome code
* Order history, and change slot or cancel with refund up to the cutoff
* Product reviews: customers who have bought a product can write, edit and delete their own review
* Staff pages for products, collection slots and the day's orders
* Custom 403, 404 and 500 pages
* Responsive layout for mobile, tablet and desktop

The project was developed using Python, Django, HTML5, CSS3 (with Bootstrap 4), JavaScript and jQuery. Data is stored in Postgres. Static and media files are served from AWS S3, payments are taken with Stripe (test mode) and emails are sent through Gmail. The application is deployed on Heroku.

This project showcases full-stack skills including:

* Relational data modelling across several Django apps
* Full CRUD for customers (reviews) and staff (products and collection slots)
* Business logic with dates, capacity and lead times
* E-commerce with Stripe payment intents, webhooks and refunds
* Authentication, authorisation and object-level permissions
* Test-driven development with Django's TestCase
* Cloud deployment with Heroku, Postgres and AWS S3
* Accessibility and documentation

**Live Site:**

https://loaf-of-life-1fd749852650.herokuapp.com/

**GitHub Repo:**

https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery

## UX Design - The 5 Planes

### 1. Strategy (Project Goals)

The strategy behind Loaf of Life was to build a real-world e-commerce site where paying unlocks something useful: a guaranteed bake at a time the customer chooses. The site answers two questions quickly: "What can I order?" and "When can I collect it?"

The target audience is local customers ordering bread for the week or a cake for a celebration. The bakery owner's goals are to be paid before baking, to cut waste and to keep each collection slot to what the kitchen can manage.

Key strategic decisions included:

* Click and collect only, with no delivery.
* Building on the Boutique Ado walkthrough's bag, checkout, Stripe, webhook and S3 code, (reused parts credited).
* Storing each size and its price in a `ProductVariant` model, so prices are always worked out on the server.
* Booking collection slots with lead times (bread from the next day, cakes 48 hours ahead) and a capacity per slot.
* A cutoff for changes and cancellation: 6pm the day before collection, or 6pm two days before for any order containing a cake.
* A 10% welcome code created only once a customer confirms their email, to give people a clear reason to register.
* Customer reviews limited to people who have bought the product, giving customers full CRUD on their own data.
* Writing automated tests first for the rules most likely to go wrong (prices, limits, slots, cutoffs, discounts and permissions).

### 2. Scope (Features)

**In Scope**

* Home page that explains the bakery and how collection works
* Products page with category filter, sorting and search
* Product pages with size, slicing and iced message options, allergens and reviews
* Shopping bag with order limits and a welcome code field
* Checkout with collection slot choice and Stripe card payment
* Order confirmation page and email
* Registration and login with email confirmation (django-allauth)
* Welcome discount code created on email confirmation, shown in a welcome email and on the profile page
* My account: contact details, welcome code and order history
* Order detail page: change collection slot or cancel and refund before the cutoff
* Reviews: create, read, update and delete own reviews
* Staff product management (add, edit, delete products and their size prices)
* Staff collection slot management (add, edit, deactivate, delete)
* Staff daily order list with order status (Paid, Ready, Collected)
* Automatic creation of missing collection slots for the next 14 days
* Custom 403, 404 and 500 pages
* Success and error messages after every action
* Responsive layouts
* README, TESTING.md, Git history and Heroku deployment

**Out of Scope**

The following features were considered but deliberately excluded from the current version of the project. They are recorded as Could Have user stories on the project board:

* Delivery
* Stock levels and daily bake limits per product
* Weekly loaf subscriptions
* One-click reorder
* Reminder emails the day before collection
* Dietary filters
* Favourite products
* Bulk closing of collection slots for holidays
* Slot capacity counted in loaves and cakes instead of orders

These features were deemed out of scope due to time constraints and the need to keep the submission focused on e-commerce, relational data, business rules, security and deployment.

**Known Limitations**

* Collection slot capacity counts orders, not the number of items in them. Order limits (6 per product, 2 cakes, 12 items) keep orders to a manageable size.
* Bank holidays are not detected automatically. Staff deactivate those slots by hand.
* Stripe runs in test mode only, so no real payments are taken.

### 3. Structure (Information Architecture)

Loaf of Life is a multi-page Django application split into apps, one for each reusable part of the site: `home`, `products`, `bag`, `checkout`, `collections_app`, `profiles`, `discounts` and `reviews`.

| Section | Description | Triggered By |
| --- | --- | --- |
| **Navbar** | Logo, Bread, Cakes, Visit us, search, Staff menu (staff only), My account, Bag with total | Always visible |
| **Home** | Hero, How it works, featured bread and cakes, register for 10% off, Visit us | `/` |
| **Products** | Product cards with category filter, sort and search | Navbar, home buttons, search |
| **Product detail** | Options, live price, allergens, reviews, review form for buyers | Product card |
| **Bag** | Items, options, quantities, welcome code, totals | Navbar bag link, Add to bag |
| **Checkout** | Contact details, collection date and slot, Stripe card payment | Secure checkout button |
| **Order confirmed** | Order number, collection slot, items and total | Successful payment |
| **Register / Login** | allauth account forms | Navbar or protected-page redirect |
| **My account** | Contact details, welcome code, order history | Navbar (logged in) |
| **Order detail** | Collection slot, change slot, cancel and refund, items | Order history |
| **Staff: products** | Add, edit and delete products and size prices | Staff menu |
| **Staff: collection slots** | Slot list and add/edit form | Staff menu |
| **Staff: daily orders** | Orders for a date, grouped by slot, with status | Staff menu |
| **403 / 404 / 500** | Custom error pages with a link home | Permission denied, missing page, server error |

**Navigation**

* Logged-out nav: logo, Bread, Cakes, Visit us, search, Register, Log in, Bag.
* Logged-in nav: as above, with My account and Log out instead of Register and Log in.
* Staff also see the Staff menu. Customers never see staff links.
* On mobile the nav collapses to a hamburger menu, with the logo and bag always visible.
* External links (directions and social media) open in a new tab.

**Information Hierarchy**

* Primary focus: what the bakery sells and how to order and collect.
* Secondary focus: product options, price and when the order can be collected.
* Supporting elements: messages under the nav, the order limits explained where they apply, and confirm steps before anything is cancelled or deleted.

### 4. Skeleton (Wireframes)

The wireframes were drawn in Balsamiq as low-fidelity layouts for the main screens on desktop and mobile. **Click a preview for the full image.** The yellow notes on each wireframe describe the behaviour.

The finished site follows the wireframes closely. The main differences are:

* The welcome code is entered in the bag, so the discount shows before checkout.
* The staff slots page has no separate Add slot button. Standard slots are created automatically and deactivated instead of deleted.
* The daily orders page gained a "To bake" list that adds up each product across the day's orders.

#### Home

[![Home wireframe](assets/wireframes/previews/1-desktop-home-loaf-of-life-preview.png)](assets/wireframes/1-desktop-home-loaf-of-life.png)

Purpose: A new visitor understands the bakery and how ordering works in one screen.

* Hero with one-sentence headline and Order bread / Order cakes buttons.
* How it works in three steps: choose, pay online, collect.
* Featured bread and cakes.
* Register for 10% off your first order, with the benefits of an account.
* Visit us with address, opening hours and directions.

#### Products

[![Products wireframe](assets/wireframes/previews/2-desktop-products-loaf-of-life-preview.png)](assets/wireframes/2-desktop-products-loaf-of-life.png)

Purpose: Browse and find.

* Category buttons (All, Bread, Cakes) and a sort dropdown.
* Product cards with photo, name and "from" price.

#### Product detail: bread

[![Bread product wireframe](assets/wireframes/previews/3-desktop-product-bread-loaf-of-life-preview.png)](assets/wireframes/3-desktop-product-bread-loaf-of-life.png)

Purpose: Choose options and add to bag.

* Half or full loaf, sliced or unsliced, quantity (max 6).
* Allergens and a live total.
* Reviews, with Edit and Delete only on the customer's own review.

#### Product detail: cake and reviews

[![Cake product wireframe](assets/wireframes/previews/4-desktop-product-cake-and-reviews-loaf-of-life-preview.png)](assets/wireframes/4-desktop-product-cake-and-reviews-loaf-of-life.png)

Purpose: Choose a cake, add a message and see reviews.

* 6 or 8 inch, optional iced message with a 0/30 character counter (+£2.00).
* 48 hours' notice and the 2-cake limit stated on the page.
* Review form shown only to customers who have bought the cake.

#### Shopping bag

[![Bag wireframe](assets/wireframes/previews/5-desktop-shopping-bag-loaf-of-life-preview.png)](assets/wireframes/5-desktop-shopping-bag-loaf-of-life.png)

Purpose: Check and adjust the order.

* Items with options, quantity update and remove.
* Order summary with iced message charges, welcome code and total.
* Order limits explained, with a contact for larger orders.

#### Checkout

[![Checkout wireframe](assets/wireframes/previews/6-desktop-checkout-loaf-of-life-preview.png)](assets/wireframes/6-desktop-checkout-loaf-of-life.png)

Purpose: Contact details, collection slot and payment on one page.

* Details pre-filled for logged-in customers.
* Collection slots that follow the lead-time and capacity rules.
* Stripe card element and order summary.

#### Order confirmed

[![Order confirmed wireframe](assets/wireframes/previews/7-desktop-order-confirmed-loaf-of-life-preview.png)](assets/wireframes/7-desktop-order-confirmed-loaf-of-life.png)

Purpose: Reassure the customer and show when to collect.

* Order number, collection date and time, items and total paid.

#### My account

[![My account wireframe](assets/wireframes/previews/8-desktop-my-account-loaf-of-life-preview.png)](assets/wireframes/8-desktop-my-account-loaf-of-life.png)

Purpose: Contact details, welcome code and order history.

#### Order detail: change or cancel

[![Order detail wireframe](assets/wireframes/previews/9-desktop-order-detail-change-cancel-loaf-of-life-preview.png)](assets/wireframes/9-desktop-order-detail-change-cancel-loaf-of-life.png)

Purpose: Change the collection slot or cancel before the cutoff.

* The page shows the actual cutoff date and time.
* Cancel asks for confirmation, then issues a Stripe refund.

#### Staff: collection slots

[![Collection slots wireframe](assets/wireframes/previews/10-desktop-staff-collection-slots-loaf-of-life-preview.png)](assets/wireframes/10-desktop-staff-collection-slots-loaf-of-life.png)

Purpose: Manage slots and capacity.

* Slot list with capacity and orders booked.
* Add or edit form with validation. Slots with orders cannot be deleted.

#### Staff: daily orders

[![Daily orders wireframe](assets/wireframes/previews/11-desktop-staff-daily-orders-loaf-of-life-preview.png)](assets/wireframes/11-desktop-staff-daily-orders-loaf-of-life.png)

Purpose: Run the day's collections.

* Orders for a chosen date, grouped by slot, with status updates.

#### Mobile

[![Mobile home wireframe](assets/wireframes/previews/12-mobile-home-loaf-of-life-preview.png)](assets/wireframes/12-mobile-home-loaf-of-life.png)
[![Mobile product wireframe](assets/wireframes/previews/13-mobile-product-loaf-of-life-preview.png)](assets/wireframes/13-mobile-product-loaf-of-life.png)
[![Mobile bag wireframe](assets/wireframes/previews/14-mobile-shopping-bag-loaf-of-life-preview.png)](assets/wireframes/14-mobile-shopping-bag-loaf-of-life.png)
[![Mobile checkout wireframe](assets/wireframes/previews/15-mobile-checkout-loaf-of-life-preview.png)](assets/wireframes/15-mobile-checkout-loaf-of-life.png)

* Nav becomes a hamburger; logo and bag stay visible.
* One column throughout. Product cards become rows.
* Bag table becomes one card per item.
* Primary buttons full width so they are easy to tap.

### 5. Surface (Look & Feel)

### Design Choices

* Cream and chocolate brown with brass details give a warm, traditional bakery feel.
* The home page explains how collection works before asking anyone to register.
* Prices, limits and lead times are stated next to the options they affect, so there are no surprises at checkout.
* Every change shows a message, and anything that cannot be undone (cancel, delete) has a confirm step.
* The cutoff is shown as a date ("until 6pm on Wednesday 9 December") instead of a rule the customer has to work out.
* Status is always written in words, not shown by colour alone.

**Colour**

![Loaf of Life colour palette](assets/loaf-of-life-colour-palette.png)

| Colour | Value | Use |
| --- | --- | --- |
| Cream | `#FBF6EC` | Page background |
| Oat | `#F1E6D2` | Cards and panels |
| Dark chocolate | `#3B2418` | Body text, headings, header, footer and primary buttons |
| Milk chocolate | `#6B4A35` | Secondary text |
| Brass | `#B08D57` | Borders, dividers and icons only (not text on cream) |
| Dark brass | `#7A5C24` | Links and small accents on cream |
| Gold | `#C9A227` | Highlights on dark chocolate only |
| Success | `#2E6B3A` | Success messages |
| Error | `#A3322A` | Error messages |

**Contrast**

Contrast was checked with the WebAIM Contrast Checker:

| Pairing | Ratio | Result |
| --- | --- | --- |
| Dark chocolate on cream | 13.4:1 | AAA |
| Dark chocolate on oat | 11.7:1 | AAA |
| Milk chocolate on cream | 7.3:1 | AAA |
| Dark brass on cream | 5.8:1 | AA |
| Gold on dark chocolate | 6.0:1 | AA |
| Brass on dark chocolate | 4.7:1 | AA |
| Success green on cream | 5.9:1 | AA |
| Error red on cream | 6.4:1 | AA |
| Brass on cream | 2.9:1 | Fails, so brass is never used for text on cream |

**Typography**

| Font | Use |
| --- | --- |
| Playfair Display (500, 700) | Headings and logo |
| Lato (400, 700) | Body text, forms and buttons |

Playfair Display was chosen as a classic serif that suits a traditional bakery, and is used only at heading sizes where it is easy to read. Lato is a clear, readable sans-serif for body text. Body text is at least 16px with a line height of 1.6, and both fonts have system fallbacks (`Georgia, serif` and `sans-serif`).

## User Stories

Stories are tracked on the following GitHub project:

[Loaf of Life user stories - Project link](https://github.com/users/Blitzgeist-69/projects/9)

Acceptance criteria and tasks are recorded on the issues. Stories are labelled Must Have, Should Have or Could Have.

**Must Have (MVP)**

* As a visitor, I want to see what the bakery sells and how collection works on the home page so that I understand what the site is for straight away.
* As a visitor, I want to browse and filter breads and cakes so that I can find what I want quickly.
* As a visitor, I want to see the price, sizes, allergens and reviews on a product page so that I can choose safely and with confidence.
* As a visitor, I want to choose a loaf size and sliced or unsliced, or a cake size and an iced message, so that I get exactly what I want.
* As a visitor, I want to add, update and remove items in my bag so that I can adjust my order before paying.
* As a visitor, I want to choose a collection slot that respects lead times so that I know when to collect my order.
* As a visitor, I want to pay securely by card so that my order is confirmed.
* As a visitor, I want clear success or failure messages and a confirmation email so that I know where I stand.
* As a visitor, I want to register and see why it's worth it so that I can decide to sign up.
* As a visitor, I want to find the bakery's address, directions and opening hours so that I know where to collect my order.
* As a customer, I want to log in and out so that my details and orders stay private.
* As a customer, I want to see my order history so that I can check past orders.
* As a customer, I want to change my collection slot before the cutoff so that I can fit collection around my plans.
* As a customer, I want to write a review of a product I've bought so that other customers can benefit from my experience.
* As a customer, I want to edit or delete my own review so that I can correct or withdraw it.
* As a staff member, I want to add, edit and delete products and their sizes so that the menu stays up to date.
* As a staff member, I want to add, edit and delete collection slots so that bookings match what the kitchen can make.

**Should Have**

* As a visitor, I want a live price that includes the £2 message charge so that I'm not surprised at checkout.
* As a customer, I want a 10% welcome code after confirming my email so that my first order is cheaper.
* As a customer, I want to apply my code at checkout so that I get my discount.
* As a customer, I want to cancel my order before the cutoff and be refunded so that I'm not charged for bread I can't collect.
* As a customer, I want my contact details saved so that checkout is faster next time.
* As a staff member, I want to see orders for each day and mark them Ready or Collected so that collections run smoothly.

**Could Have (not in this release)**

* As a customer, I want to reorder a previous order in one click so that regular orders are quick.
* As a customer, I want a reminder email the day before collection so that I don't forget.
* As a visitor, I want to filter by dietary need so that I can find suitable products.
* As a customer, I want to save favourite products so that I can find them again.
* As a customer, I want a weekly loaf subscription so that my bread is ordered automatically.
* As a staff member, I want to close several slots at once so that holidays are quick to set up.

See [Future Features](#future-features).

## Features

Each feature below links to the user story it meets. More screenshots of every feature, and the tests behind them, are in [TESTING.md](TESTING.md).

### Every page

**Header and navigation**

The header shows the logo, the Bread, Cakes, All products and Visit us links, a search box, My account and the bag total. Below 992px wide, the links fold into a menu button. Staff also see a Staff menu with their pages. A "Skip to main content" link appears on the first Tab key press, so keyboard users can jump past the header.

![Header and menu](documentation/testing/manual/nav-02-menu.png)

![Staff menu](documentation/testing/manual/nav-07-staff-menu.png)

**Messages**

Every action shows a toast message confirming what happened, or explaining what went wrong, such as an order limit or a full slot. (US08)

**Footer**

The footer shows the bakery's address, help links and social links.

![Footer](documentation/testing/manual/nav-09-footer.png)

**Error pages**

Custom 403, 404 and 500 pages keep the site's header and footer, and link back to the home page.

![404 page](documentation/testing/manual/err-01-404.png)

### Home page (US01, US09, US10)

The home page explains the bakery in one screen: a hero with Order bread and Order cakes buttons, How it works in three steps (choose, pay online, collect), three featured breads and cakes, a panel explaining the benefits of registering, including the 10% welcome code, and a Visit us section with the address, opening hours and a Google map (The map was not captured by the full page Dev Tools screenshot but is shown in other evidence).

![Home page](documentation/testing/user-stories/us01-home.png)

![Visit us](documentation/testing/user-stories/us10-visit-us.png)

### Shopping

**Products page (US02)**

All products, or just Bread or Cakes, with their "from" price. Products can be sorted by price or name. The search checks names, descriptions and categories, and understands words like "loaf", "loaves" and "gateau".

![Products page](documentation/testing/user-stories/us02-browse.png)

**Product page (US03, US04, US18)**

Each product shows its sizes and prices, allergens, average rating and reviews. Bread can be ordered sliced or unsliced. Cakes can have an iced message of up to 30 characters for £2.00. The price updates as soon as the size or message changes, so there are no surprises at checkout.

![Product page](documentation/testing/user-stories/us03-product.png)

![Live price with an iced message](documentation/testing/user-stories/us18-live-price.png)

**Shopping bag (US05, US20)**

The bag lists each item with its size, slicing and message. Quantities can be updated or removed. Order limits (6 of one item, 2 cakes, 12 items) are checked with a clear message. Logged-in customers enter their welcome code here and see the discount straight away.

![Shopping bag](documentation/testing/user-stories/us05-bag.png)

![Welcome code applied in the bag](documentation/testing/user-stories/us20-apply-code.png)

### Checkout

**Collection slots (US06)**

Customers choose a collection time at checkout. Slots are grouped by day for the next 14 days, with no Sundays. Bread can be collected from tomorrow if ordered before 6pm. Cakes need 48 hours' notice. Full slots are shown but can't be chosen. Missing slots are created automatically.

![Choosing a collection slot](documentation/testing/user-stories/us06a-slots.png)

**Payment (US07, US08)**

Card payments go through Stripe. A brown overlay with a spinner shows while the payment is confirmed. A declined card shows an error and no order is made. The success page shows the order, collection time and total, and a confirmation email is sent. If the browser closes during payment, the Stripe webhook still creates the order.

![Payment](documentation/testing/user-stories/us07-payment.png)

![Order confirmed](documentation/testing/manual/chk-09-success.png)

![Confirmation email](documentation/testing/email/email-03-order.png)

### Accounts

**Registration and login (US09, US11)**

Registration and login use django-allauth, with email confirmation. Pages that need an account send visitors to log in.

![Registration](documentation/testing/user-stories/us09a-register.png)

**Welcome code (US19)**

Confirming an email address creates a 10% welcome code, which is emailed to the customer and shown on their profile. It works only for its owner, only once, and is only used up by a successful payment. If the order is later cancelled, the code can be used again.

![Welcome code email](documentation/testing/email/email-02-welcome.png)

**My profile (US12, US22)**

Customers save their name and phone number, which fill in the checkout form next time. The profile also shows their welcome code and their order history.

![My profile](documentation/testing/user-stories/us12-history.png)

**Changing or cancelling an order (US13, US21)**

Before the cutoff (6pm the day before collection, or two days before for cakes), customers can move their order to another slot or cancel it. Cancelling refunds the payment through Stripe, frees the place in the slot and sends a cancellation email. The order page shows the exact cutoff time.

![Changing the collection slot](documentation/testing/user-stories/us13-change-slot.png)

![Cancelling an order](documentation/testing/user-stories/us21-cancel.png)

**Reviews (US14, US15)**

Only customers who have bought a product can review it, once each, with a 1 to 5 star rating. Authors can edit or delete their own review. Everyone else gets a 403 page.

![Writing a review](documentation/testing/user-stories/us14-review.png)

### Staff pages

All staff pages check that the user is staff. Customers get a 403 page and visitors are sent to log in.

**Products (US16)**

Staff add, edit and delete products, with all their sizes and prices on the same form. Sizes or products that have already been ordered can't be deleted, so order history is kept.

![Staff product management](documentation/testing/user-stories/us16-staff-products.png)

**Collection slots (US17)**

Staff see every slot with its bookings, change capacities, deactivate slots for holidays, and delete extra slots that have no orders. Capacity can't be set below the number of bookings.

![Staff collection slots](documentation/testing/user-stories/us17-staff-slots.png)

**Daily orders (US23)**

Staff see one day's orders grouped by collection time, with each customer's items, slicing and iced messages, and a "To bake" list adding up each product. Orders are marked Ready, then Collected.

![Staff daily orders](documentation/testing/user-stories/us23-daily-orders.png)

## Business Rules

| Rule | Detail |
| --- | --- |
| Opening hours | Monday to Saturday 8am to 5pm, closed Sunday |
| Collection slots | 8–10am, 10am–12pm, 12–2pm, 2–4pm and 4–5pm, Monday to Saturday. Default capacity 4 orders per slot, which staff can change |
| Booking window | Up to 14 days ahead. Missing slots for the next 14 days are created automatically (no Sundays). Staff deactivate bank holiday slots by hand; an existing slot is never recreated or changed |
| Bread lead time | Ordered before 6pm: collect from tomorrow. Ordered after 6pm: collect from the day after tomorrow |
| Cake lead time | At least 48 hours' notice |
| Full slots | Shown as Full and cannot be chosen |
| Order limits | Up to 6 of any one product, 2 cakes and 12 items per order. Larger or event orders by email |
| Iced message | Optional, up to 30 characters, £2.00 per cake |
| Change or cancel cutoff | 6pm the day before collection, or 6pm two days before if the order contains a cake. Mixed orders follow the cake rule. The order page shows the actual date and time |
| Cancellation | Status becomes Cancelled, a Stripe refund is issued and the slot place is freed |
| Welcome discount | 10% off the whole order, including iced message charges. One code per customer, created when they confirm their email, usable once, and only used up by a successful payment |
| Reviews | Only customers with a paid order for the product. One review per product. Only the author can edit or delete it |
| Time zone | All times are UK time (`Europe/London`), including across clock changes |

## Entity Relationship Diagram

Loaf of Life uses Django's built-in `User` and nine project models across its apps. Four of them are custom models written for this project: `CollectionSlot`, `ProductVariant`, `DiscountCode` and `Review`. The others are adapted from the Boutique Ado walkthrough.

**Click preview for the full image.**

[![Loaf of Life ERD](assets/loaf-of-life-entity-relationship-diagram-preview.png)](assets/loaf-of-life-entity-relationship-diagram.png)

**Cardinality**

* One user has exactly one profile, created automatically when they sign up.
* One profile can have many orders. Guest orders have no profile.
* One profile has at most one discount code. A code can be used on at most one order.
* One collection slot can have many orders. Each order belongs to exactly one slot.
* One order has one or more line items. Each line item points at exactly one product variant.
* One category can have many products. One product has one or more variants (sizes and prices).
* One product can have many reviews. One user can write many reviews, but only one per product.

**Why this shape**

* Sizes and prices live in `ProductVariant`, so the price charged always comes from the database, never from the page.
* Line items record the variant, slicing and iced message, so the bakery sees exactly what to bake.
* Orders link to a slot instead of storing a date and time, so capacity can be counted with one query.
* Paid orders are never deleted. Cancelling changes the status, so order history is kept.

## Data Schema

### PRODUCT VARIANT (custom)

![PRODUCT VARIANT](assets/loaf-of-life-productvariant-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| product | ForeignKey(Product) | CASCADE |
| size_label | CharField | e.g. Half loaf, Full loaf, 6 inch, 8 inch |
| price | DecimalField | GBP |
| sku | CharField | Unique |

### COLLECTION SLOT (custom)

![COLLECTION SLOT](assets/loaf-of-life-collectionslot-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| date | DateField | Monday to Saturday only |
| start_time | TimeField | |
| end_time | TimeField | Must be after start_time |
| capacity | PositiveIntegerField | Default 4, at least 1 |
| is_active | BooleanField | Staff deactivate bank holidays |

Unique together: date and start_time. Method `is_full()` counts paid orders against capacity.

### DISCOUNT CODE (custom)

![DISCOUNT CODE](assets/loaf-of-life-discountcode-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| user_profile | OneToOneField(UserProfile) | One code per customer |
| code | CharField | Unique |
| percent | PositiveIntegerField | 10 |
| used | BooleanField | |
| used_at | DateTimeField | Null until used |
| order | ForeignKey(Order) | Null until used |

### REVIEW (custom)

![REVIEW](assets/loaf-of-life-review-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| product | ForeignKey(Product) | CASCADE |
| user | ForeignKey(User) | CASCADE |
| rating | PositiveSmallIntegerField | 1 to 5 |
| comment | TextField | |
| created_at | DateTimeField | auto_now_add |
| updated_at | DateTimeField | auto_now |

Unique together: product and user.

### PRODUCT (adapted)

![PRODUCT](assets/loaf-of-life-product-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| category | ForeignKey(Category) | SET_NULL |
| name | CharField | |
| description | TextField | |
| allergens | CharField | Added for this project |
| image | ImageField | Stored on S3 |

### ORDER (adapted)

![ORDER](assets/loaf-of-life-order-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| order_number | CharField | Generated |
| user_profile | ForeignKey(UserProfile) | Null for guest orders |
| full_name, email, phone_number | CharField / EmailField | Address and delivery fields removed |
| collection_slot | ForeignKey(CollectionSlot) | PROTECT |
| status | CharField | Paid, Ready, Collected, Cancelled |
| order_total | DecimalField | |
| discount_amount | DecimalField | |
| grand_total | DecimalField | |
| original_bag | TextField | For the webhook |
| stripe_pid | CharField | Used for refunds |

### ORDER LINE ITEM (adapted)

![ORDER LINE ITEM](assets/loaf-of-life-orderlineitem-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| order | ForeignKey(Order) | CASCADE |
| variant | ForeignKey(ProductVariant) | Replaces product and product_size |
| sliced | BooleanField | |
| iced_message | CharField | Max 30, blank allowed |
| message_charge | DecimalField | £2.00 if a message is added |
| quantity | IntegerField | |
| lineitem_total | DecimalField | |

### USER PROFILE (adapted)

![User profile data schema](assets/loaf-of-life-userprofiles-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| user | OneToOneField(User) | One profile per user, CASCADE on delete |
| default_full_name | CharField(50) | Optional |
| default_phone_number | CharField(20) | Optional |

Saved details pre-fill checkout. Address and country fields removed because orders are collected, not delivered. Created automatically when a user signs up.

### CATEGORY (from Boutique Ado)

![Category data schema](assets/loaf-of-life-category-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| name | CharField(254) | Programmatic name: bread or cakes |
| friendly_name | CharField(254) | Optional display name: Bread or Cakes |

Unchanged from Boutique Ado.

### USER (Django built-in)

![User data schema](assets/loaf-of-life-user-data-schema.png)

| Field | Type | Notes |
| --- | --- | --- |
| username | CharField(150) | Unique |
| email | EmailField(254) | Unique, must be confirmed before first login |
| password | CharField(128) | Stored hashed by Django |
| is_staff | BooleanField | True for bakery staff, unlocks the staff pages |
| date_joined | DateTimeField | Set when the account is created |

Django's built-in model, created by django-allauth sign-up. Only the fields this project uses are shown.

Every model also has an automatic `id` primary key, which is left out of the text tables above.

**Derived values (not stored)**

* Change cutoff = 6pm on the day before collection, or two days before if the order contains a cake (`Order.change_cutoff()`).
* Slot places left = capacity minus paid orders in that slot.
* Available slots = active, not full, within 14 days, after the bag's lead time, not Sunday.

## E-commerce and Payments

* Payments use Stripe payment intents in test mode, in GBP.
* The total is worked out on the server, including iced message charges and the welcome discount, before the payment intent is created.
* A loading overlay shows while Stripe confirms the payment. A declined card shows an error and nothing is charged.
* Stripe webhooks create the order if the browser closes before the confirmation page loads. The bag, collection slot and welcome code travel in the payment metadata.
* Cancelling before the cutoff issues a refund with `stripe.Refund.create`.
* Test cards: `4242 4242 4242 4242` (succeeds) and `4000 0000 0000 0002` (declined), with any future expiry date and any CVC.

## Security

* `SECRET_KEY`, the database URL, and the Stripe, AWS and email keys live in `env.py` locally and in Heroku Config Vars in production. `env.py` is listed in `.gitignore`.
* `DEBUG` is only on when the `DEVELOPMENT` environment variable is set, so it is off on Heroku.
* Pages that need an account use `@login_required`; logged-out users are redirected to the login page.
* Customers can only open their own orders. Another customer's order number returns a 404 page.
* Staff pages check `is_staff`. A customer typing a staff URL gets a custom 403 page, and staff links are only shown to staff.
* Only a review's author can edit or delete it. Anyone else gets a 403 page.
* Prices, discounts, order limits, slot rules and cutoffs are all checked on the server, not just in the browser.
* Login and registration pages redirect logged-in users.
* Passwords are hashed by Django. CSRF protection is left on.
* All of the above was tested on the deployed site with `DEBUG` off.

## Technologies Used

* Balsamiq - Wireframes
* Python 3.11
* Django 3.2.25
* django-allauth 0.50.0 - Registration, login and email confirmation
* django-crispy-forms 1.14.0 - Form layout
* django-storages 1.13.2 and boto3 - AWS S3
* Stripe 5.5.0 and Stripe.js v3 - Payments
* Adobe Firefly AI - Image creation for Hero and products
* squoosh.app - Image optimization
* Pillow - Images
* Postgres
* dj-database-url
* psycopg2
* gunicorn
* HTML5
* CSS3
* JavaScript and jQuery 3.5.1
* Bootstrap 4.4.1 - Layout
* Font Awesome - Icons/Favicon
* Google Fonts - Playfair Display and Lato
* AWS S3 - Static and media files
* Gmail SMTP - Emails
* GitHub and GitHub Projects - Code repository and agile planning
* Heroku - Deployment
* VS Code - Development
* W3C Markup Validation Service - Testing
* W3C CSS Validation Service - Testing
* JSHint - Testing
* pep8ci / flake8 - Testing
* Chrome DevTools and Lighthouse - Testing
* coolors.co - Colour palette


**Version note:** Django 3.2 and Python 3.11 were chosen to match the Code Institute syllabus and the Boutique Ado walkthrough this project builds on. Django 3.2 is past its end of life; see [Future Features](#future-features) for the upgrade plan.

## Code and Media Attribution

* Code Institute Boutique Ado walkthrough - the bag, checkout, Stripe and webhook handling, profiles, product management and S3 set-up were adapted from this walkthrough. Adapted code is marked with a comment above it.
* Bootstrap 4.4.1, jQuery and Popper.js
* Google Fonts - Playfair Display and Lato
* Font Awesome
* Product photographs and Hero image - Adobe Firefly AI

## Deployment

Loaf of Life is built with Django and hosted on Heroku, with a Postgres database, AWS S3 for static and media files, Stripe for payments and Gmail for email. Secret values stay out of GitHub. Locally they go in a file called `env.py`. On Heroku they go in Config Vars.

**Live site:**

https://loaf-of-life-1fd749852650.herokuapp.com/

**GitHub repository:**

https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery

### Environment variables

`loaf_of_life/settings.py` reads these values from the environment:

| Variable | Local (`env.py`) | Heroku Config Var | What it is for |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes | Yes | Django secret key |
| `DATABASE_URL` | Yes | Yes | Postgres database URL |
| `DEVELOPMENT` | `True` | Not set | Turns on DEBUG and the console email backend locally |
| `STRIPE_PUBLIC_KEY` | Yes | Yes | Stripe publishable test key |
| `STRIPE_SECRET_KEY` | Yes | Yes | Stripe secret test key |
| `STRIPE_WH_SECRET` | Yes (Stripe CLI secret) | Yes (endpoint secret) | Verifies webhook requests |
| `USE_AWS` | Not set | `True` | Serves static and media files from S3 |
| `AWS_ACCESS_KEY_ID` | No | Yes | AWS IAM user access key |
| `AWS_SECRET_ACCESS_KEY` | No | Yes | AWS IAM user secret key |
| `EMAIL_HOST_USER` | No | Yes | Gmail address that sends emails |
| `EMAIL_HOST_PASS` | No | Yes | 16-character Gmail app password |

`env.py` is listed in `.gitignore`, so it is not committed.

### Files Heroku needs

These files are in the project root:

- `Procfile` — `web: gunicorn loaf_of_life.wsgi:application`
- `.python-version` — `3.11`, so Heroku uses the latest Python 3.11 release (Django 3.2's email sending does not work on Python 3.12)
- `requirements.txt` — all packages with exact versions

### Local deployment

1. Clone the repository and open the project folder

`git clone https://github.com/Blitzgeist-69/loaf-of-life-artisanal-bakery.git`

`cd loaf-of-life-artisanal-bakery`

2. Create and activate a virtual environment with Python 3.11

`py -3.11 -m venv .venv`

`.venv\Scripts\activate`

3. Install the packages

`pip install -r requirements.txt`

4. Create `env.py` in the same folder as `manage.py`

`import os`

`os.environ["SECRET_KEY"] = "replace-with-random-key"`

`os.environ["DATABASE_URL"] = "postgres://USER:PASSWORD@HOST:PORT/NAME"`

`os.environ["DEVELOPMENT"] = "True"`

`os.environ["STRIPE_PUBLIC_KEY"] = "pk_test_..."`

`os.environ["STRIPE_SECRET_KEY"] = "sk_test_..."`

`os.environ["STRIPE_WH_SECRET"] = "whsec_..."`

5. Apply the migrations and load the product data

`python manage.py migrate`

`python manage.py loaddata categories_1`

`python manage.py loaddata products_1`

`python manage.py loaddata variants_1`

6. Create a superuser for Django admin and the staff pages

`python manage.py createsuperuser`

7. Start the development server

`python manage.py runserver`

8. Open http://127.0.0.1:8000/ in the browser

9. To test webhooks locally, run the Stripe CLI in a second terminal

`stripe listen --forward-to localhost:8000/checkout/wh/`

and copy the `whsec_...` secret it prints into `env.py`.

### Heroku deployment

Heroku app name: 'loaf-of-life'

I deployed from the Heroku dashboard connected to GitHub.

**a.** Log in at https://heroku.com/ and create a new app.

**b.** Open 'Settings' — 'Config Vars' and add every Heroku variable in the table above. Do not add `DEVELOPMENT`.

**c.** Open the 'Deploy' tab, choose GitHub, connect the `Blitzgeist-69/loaf-of-life-artisanal-bakery` repository and deploy the `main` branch.

**d.** Wait for the build to finish. With `USE_AWS` set, `collectstatic` uploads the static files to S3.

**e.** Open 'More' — 'Run console' and run:

`python manage.py migrate`

`python manage.py loaddata categories_1`

`python manage.py loaddata products_1`

`python manage.py loaddata variants_1`

`python manage.py createsuperuser`

**f.** Open the live site and confirm it matches local.

### AWS S3

**a.** Create an S3 bucket in the AWS console with public access to objects allowed, static website hosting turned on, a CORS configuration and a bucket policy allowing `s3:GetObject`.

**b.** In IAM, create a user group with a policy giving full access to this bucket only, and add a user to it.

**c.** Copy the user's access key and secret into the Heroku Config Vars and set `USE_AWS` to `True`.

**d.** Upload product images to a `media` folder in the bucket.

**e.** The bucket uses these settings, from its 'Permissions' tab.

Cross-origin resource sharing (CORS):

```json
[
    {
        "AllowedHeaders": [
            "Authorization"
        ],
        "AllowedMethods": [
            "GET"
        ],
        "AllowedOrigins": [
            "*"
        ],
        "ExposeHeaders": []
    }
]
```

Bucket policy, allowing anyone to read (but not change) the site's files:

```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::loaf-of-life-artisanal-bakery/*"
        }
    ]
}
```

### Stripe

**a.** In the Stripe dashboard (test mode), copy the publishable and secret keys into the Config Vars.

**b.** In Workbench — 'Webhooks', create an event destination for `https://loaf-of-life-1fd749852650.herokuapp.com/checkout/wh/` (with the final slash), choose the `payment_intent.succeeded` and `payment_intent.payment_failed` events, and save.

**c.** Reveal the destination's signing secret and add it to the Config Vars as `STRIPE_WH_SECRET`, then redeploy.

**d.** Place a test order with card `4242 4242 4242 4242` and check that the webhook deliveries show a 200 response.

### Gmail

**a.** Turn on 2-step verification on the Gmail account.

**b.** Create an app password and add it to the Config Vars as `EMAIL_HOST_PASS`, with the Gmail address as `EMAIL_HOST_USER`.

### Example logins for assessment

Example staff and customer logins are provided with the project submission, not in this repository.

## Testing

A full record of all testing (automated tests written test-first, user story validation, manual testing, HTML/CSS/JavaScript/Python validators, Lighthouse and accessibility checks, responsiveness, permission checks with `DEBUG` off, Stripe payment tests, and bugs encountered and fixed) can be found in the separate **[TESTING.md](./TESTING.md)** file.

## Future Features

These Could Have user stories were considered and deliberately left out of this release to meet the deadline:

* One-click reorder of a previous order.
* A reminder email the day before collection.
* Filtering products by dietary need (vegan, gluten-free, nut-free).
* Showing when a product has sold out for a day, with daily bake limits.
* Saving favourite products.
* A weekly loaf subscription with Stripe subscriptions.
* Uploading a photo or design for a celebration cake.
* Closing several collection slots at once for holidays.
* Slot capacity counted in loaves and cakes instead of orders.

**Technical upgrade**

* Move to Django 5.2 LTS and Python 3.13, with the latest django-allauth, crispy-forms 2 with crispy-bootstrap4, Stripe, boto3 and django-storages, before Python 3.11 reaches end of life in October 2027. The automated test suite is the safety net for this upgrade.
