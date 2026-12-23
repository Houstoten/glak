# Sell in more countries, currencies and languages

Extend a shop or a paid product from one country to several. Prices, taxes, languages, dates and addresses are right for each market, old orders keep the values they were made with, and the next country is mostly data and not new code.

## In short

**Usual way:** Most small shops use a ready shop system or a hosted payment page, with one base currency, and add languages first. Shop systems now offer a "market" that joins country, currency, language and price, so a team with its own code can use the same model. We found no survey, so the order of steps is our judgement. The sign that you need more is real demand from one country together with customers who stop at the price or at payment.

**Simpler option:** Keep one currency and one main language, and let people abroad buy in that currency. Set the tax rules in the shop system or let a hosted checkout calculate them. Store the currency code, the exact amounts and the tax with every order from the first day. This is how a small shop usually starts. It stops being enough when customers leave because of the foreign price, when local payment methods need the local currency, or when price and tax must be shown in a local way.

**Too much when:** You only want to translate the pages. Currency and tax can stay as they are. An app store, a marketplace or a payment company that is the legal seller handles price, tax and invoices for you.

**Traps:**
- **An amount never exists without its currency, and different currencies are never added.** Without value-object, a customer with orders of 40 euros and 36 pounds is shown as having spent 76 euros.
- **A placed order shows the same amounts, tax and conditions years later.** Without copied values in the order, a new tax rate changes old invoices, and a deleted market removes the return period from orders that still have one.
- **The price that the customer sees is the price that is charged.** Without one setting for "price includes tax" that every calculation reads, tax is added a second time at checkout.
- **A final amount has the real decimals of its currency, and is sent in the unit that the payment service expects.** Without the service's own table in adapter, 500 yen is sent as 50,000.

**Try first:** Buy, pay partly and refund in euros, yen and Kuwaiti dinars, with a percentage discount and tax. Expect: Lines, order total, invoice and payment are equal to the last unit that the payment service accepts. Several part refunds end at exactly the amount paid. Check the amount in the payment service, not only in your database.

**Sources:**
- Shop currency, WooCommerce documentation: "Each WooCommerce store can set one base currency." https://woocommerce.com/document/shop-currency/
- Rachel Andrew, co-owner of a very small British company that sold the software Perch, 2014: New rules made small sellers of digital goods charge the tax rate of each EU customer's country. Looking up the rate was the easy part. They also had to keep two matching facts about where the customer is, such as billing address and network address, and found no good answer for a buyer on a trip. She wrote it before the start date, so it shows the plan and not the result. https://rachelandrew.co.uk/archives/2014/11/20/implementing-the-new-eu-vat-rules/
- spree/spree: A market is a row with its countries and its legal seller. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/market.rb#L22-L30
- pretix/pretix: Each ticket in an order stores its own tax rate, code and amount. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/orders.py#L2789-L2808
- woocommerce/woocommerce: The shop has one currency setting, with a place where an extension can change the answer. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/includes/wc-core-functions.php#L494-L496

## Fits when
- The product sells in one country, and a second one with another currency, language or tax rule is planned.
- The code contains one currency, one tax rate or one language as a fixed value.
- Customers from abroad already buy, and prices, invoices or emails are wrong for them.

## Too much when
- You only want to translate the pages. Currency and tax can stay as they are.
- An app store, a marketplace or a payment company that is the legal seller handles price, tax and invoices for you.
- Nobody has asked for another country yet. Store currency codes, exact amounts and UTC times now, and leave the rest.

## Simpler option
Keep one currency and one main language, and let people abroad buy in that currency. Set the tax rules in the shop system or let a hosted checkout calculate them. Store the currency code, the exact amounts and the tax with every order from the first day. This is how a small shop usually starts. It stops being enough when customers leave because of the foreign price, when local payment methods need the local currency, or when price and tax must be shown in a local way.

## What most teams do
Most small shops use a ready shop system or a hosted payment page, with one base currency, and add languages first. Shop systems now offer a "market" that joins country, currency, language and price, so a team with its own code can use the same model. We found no survey, so the order of steps is our judgement. The sign that you need more is real demand from one country together with customers who stop at the price or at payment.

**The examples below:** WooCommerce shows the usual start with one currency. Spree shows the market model that larger shop systems use. pretix is special because each event has one place and one currency, but its saved tax and language are the usual way.
- Shop currency, WooCommerce documentation (official docs): "Each WooCommerce store can set one base currency." The default of a widely used shop system is one currency for each shop. https://woocommerce.com/document/shop-currency/
- Markets, Shopify documentation for developers (official docs): "expect to deal with money values in various presentment currencies" Another widely used shop system shows prices in several currencies, so every part that reads a price must expect more than one. https://shopify.dev/docs/apps/build/markets
- Managing multi-regional and multilingual sites, Google Search documentation (official docs): "Google recommends using different URLs for each language version of a page" The recommendation of the largest search engine is a separate page address for each language. https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Rachel Andrew, co-owner of a very small British company that sold the software Perch, 2014:** New rules made small sellers of digital goods charge the tax rate of each EU customer's country. Looking up the rate was the easy part. They also had to keep two matching facts about where the customer is, such as billing address and network address, and found no good answer for a buyer on a trip. She wrote it before the start date, so it shows the plan and not the result. "The big issue is how do you prove the place of supply." **For you:** Tax on digital goods also needs stored evidence and a rule for facts that disagree. The rules have changed since 2014, so ask an adviser, or let a payment company be the legal seller. https://rachelandrew.co.uk/archives/2014/11/20/implementing-the-new-eu-vat-rules/
- **Slack, a team chat company, 2017:** Slack added French, German and Spanish. About 20,000 texts in 2,000 files had to be prepared by hand. A fake language with accents and longer words showed missed texts and layouts that were too narrow before any translation existed. "It took almost exactly a year to complete, and nearly everyone in the company supported the effort in some way." **For you:** Put new texts into a translation function early, because doing it later is the large cost. The fake language is cheap and suits a small team. This report is only about language, not prices or tax. https://slack.engineering/localizing-slack/

Not found: A first-hand report by a company about adding currencies: prices for each market, rounding, refunds and old orders. Results were guides by companies that sell payment or tax products, and a list of rounding tips.

## Patterns in it
- [Value Object](patterns/value-object.md): Keeps an amount and its currency together as one exact value. Adding two currencies is an error.
- [Internationalization](patterns/internationalization.md): Keeps texts, plural forms and the formats of dates and numbers outside the code, for each language.
- [Strategy](patterns/strategy.md) (optional): Chooses the tax calculation for a market. It is needed when some markets use your own table and others an outside tax service.
- [Adapter](patterns/adapter.md): Changes amounts, addresses and country codes into the form that each payment, tax or delivery service expects.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Adds currency and market to existing prices and orders in small steps, with the old country as the first value.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Opens a new market for staff first, then for customers, and closes it again without a release.
- [Timeout](patterns/timeout.md) (optional): Needed with an outside tax service. It limits the wait, with a decision about what checkout does when it does not answer.
- [Cache Invalidation](patterns/cache-invalidation.md) (optional): Keeps saved pages apart by market and language, so a visitor never sees the price of another country.

## Related pages
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Change a live database schema without stopping the application](zero-downtime-schema-change.md)
- [Merge duplicated code or leave the copies](merge-or-keep-duplicated-code.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)

## How it fits together
Our summary, not evidence.
1. Start with one new country, and choose it by real demand. Write down what is needed there for currency, language, payment methods, tax, invoice, returns, delivery and support.
2. Ask a tax adviser for each country before you open it. Where you must register, which rate applies and what an invoice must show are legal questions. This page only says where to put the answers.
3. Make a market a row of data. It holds the countries, the currency, the languages, whether prices include tax, and the legal seller. The code asks the market and never tests for a country name.
4. Keep language, country and currency as three separate choices. A person in Switzerland may read French and pay in francs. Suggest a market from the location, but let the visitor change it, and decide tax from the address or other accepted proof.
5. Store money as an exact decimal, or as a whole number of the smallest unit, always with the ISO currency code. Never use binary floating point, the normal number type for fractions, which cannot store 0.10 exactly. Yen has no decimals and the Kuwaiti dinar has three.
6. Convert amounts for each payment service by that service's own table, and not only by the ISO decimals. Stripe, for example, expects 500 for 5 Icelandic kronur, although this currency has no decimals. A wrong table charges 100 times too much or too little.
7. Write down the rounding rule once, for each line or for the whole order, and use it in the shop, the invoice and the payment. Ask the tax adviser which rule is allowed. Unit prices and tax rates may keep more decimals than the final amounts.
8. When you split a discount, a tax or a part refund over several lines, give the units that are left over to lines by a fixed rule, so that the parts add up to the whole.
9. Calculate tax by the kind of price. If 20 percent is added, the tax is the price times 0.20. If it is included, the tax is the price times 0.20 divided by 1.20, so 50 contains 8.33 and not 10.
10. Decide what a buyer pays who owes no tax, for example some business buyers or exports. It can be the full entered price or the price without the tax. Do not leave it to chance.
11. Set a price for each market. A daily exchange rate gives unstable and strange prices. If you convert, do it when you set the price, and store the rate and its time.
12. Copy the facts into the order when it is placed. These are the currency, unit prices, tax rates and amounts, address, language, seller and the texts that matter legally. Later changes to a market or a tax rate must not change them. For digital goods the tax often depends on where the buyer is, so also keep the proof of the country that the tax adviser asks for.
13. Refund in the currency of the order, from the stored amounts and tax rates, and never with today's price, rate or exchange rate. Lock the order while you check that all refunds together, for each line and for the order, are not more than was paid. The last part refund takes what is left after rounding.
14. Calculate tax in one place. The input is seller, buyer address and type, items and date, and the output is lines with rate, amount and reason. Give each rate a first and last valid day. In the EU an invoice may use any currency, but it must show the VAT that is owed in the national currency (VAT Directive, article 230), so store that exchange rate too. Ask a tax adviser for the rules of each country. Decide what checkout does if the service is down.
15. Move texts into message files. Use whole sentences with named places for values, and plural rules from a library, because some languages have one form and others have more than two. Decide which language is shown when a translation is missing.
16. Store moments in UTC, and show them in the time zone that matters, such as that of the event or shop. Keep the zone name for future local times. Format dates and numbers with the language settings, and read typed numbers with the same settings.
17. Use flexible address fields by country. Do not require a state or a postal code everywhere. Ask for a full name, and do not assume first and last name.
18. Give each language and market its own page address, and link the versions with hreflang, the mark that tells search engines about other languages. Do not send visitors away automatically from the page that they opened.
19. In reports, show totals for each currency. If you need one total, convert with a stored rate and name the rate.

## What must stay true
- **An amount never exists without its currency, and different currencies are never added.** Without value-object, a customer with orders of 40 euros and 36 pounds is shown as having spent 76 euros.
- **A placed order shows the same amounts, tax and conditions years later.** Without copied values in the order, a new tax rate changes old invoices, and a deleted market removes the return period from orders that still have one.
- **The price that the customer sees is the price that is charged.** Without one setting for "price includes tax" that every calculation reads, tax is added a second time at checkout.
- **A final amount has the real decimals of its currency, and is sent in the unit that the payment service expects.** Without the service's own table in adapter, 500 yen is sent as 50,000.
- **All refunds of an order together are never more than the customer paid, in the same currency.** Without the exact amounts of value-object, 9.75 dollars are refunded as 10, or three refunds of rounded parts add up to more than the payment.
- **Opening or closing a market needs no change in the order code.** Without markets as data, tests for country names spread through checkout, emails and invoices, and one of them is forgotten.
- **A failing tax service does not lead to orders with a silent tax of zero.** Without timeout and a decided answer, checkout continues with no tax, and the seller must pay it later.

## Tests worth having
- **Three kinds of currency:** Buy, pay partly and refund in euros, yen and Kuwaiti dinars, with a percentage discount and tax. Expect: Lines, order total, invoice and payment are equal to the last unit that the payment service accepts. Several part refunds end at exactly the amount paid. Check the amount in the payment service, not only in your database.
- **Price with tax:** Enter 50 as a price that includes 20 percent tax, and buy from that market. Do the same with the delivery price. Expect: The customer pays 50, and the invoice shows 8.33 as tax. A business buyer without tax pays what your written rule says.
- **Changed rules:** Place an order, then change the tax rate, the price and the market's currency, and delete the market. Expect: The order, its invoice, its return period and a refund are unchanged.
- **Typed number:** Enter 49,50 with German settings and save it three times without another change. Expect: The stored price is 49.50 each time.
- **Tax service down:** Make the tax service slow, then unavailable, during checkout. Expect: Checkout follows the written rule within the time limit. Orders to check later are marked.
- **Languages:** Show counts of 0, 1, 2, 5 and 21 in Polish, Arabic and Japanese, and remove one translation. Expect: The right form is used, and the missing text appears in the chosen other language, not as a key.
- **Page seen by another market:** Open the same product from two markets, one after the other, through the cache. Expect: Each visitor sees the right currency and language.

## spree/spree
Spree, an open-source shop system in Ruby. Markets are part of its data since version 5.4 of April 2026. License: BSD-3-Clause.

**Limits of this example:** The rules for tax and exact money were first released in version 6 at the end of October 2026, and the repair for deleted markets came later. They do not have long use behind them. The faults below are better evidence than the solution. The rule "every customer pays the entered price" means that the seller earns less where tax is higher. At the version we read, deleting a tax rate still removes the link from old tax lines, but the copied rate stays. We read the code and did not run it.

**Code and documents:**
- A market is a row with its countries and its legal seller. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/market.rb#L22-L30
- Currency, language and at least one country are required for each market. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/market.rb#L92-L96
- A closed market is hidden, not removed, because old orders still need its rules. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/market.rb#L44-L49
- The rate and its name are copied into each tax line. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/tax_line.rb#L2-L6
- All tax goes through one interface, whether the shop's own table or an outside service calculates it. https://github.com/spree/spree/blob/31135f4c87cb/spree/core/app/models/spree/tax_provider/base.rb#L3-L12

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-29 (issue): "as soon as a GB address is on the order" A price of 50 pounds that included tax became 60 at checkout. The market had a setting for this, but the calculation did not read it. https://github.com/spree/spree/issues/14767
- 2026-10-19 (pull request, merged): "Whether a price includes tax was also split across three places" The fix made the market's setting the only one, and removed the automatic price change for buyers in other countries. Placed orders keep their recorded tax. https://github.com/spree/spree/pull/14833
- 2026-10-09 (pull request, merged): "a price entered as €49,50 was saved as €4950" Typed numbers were read with the wrong decimal sign. The same change removed inexact numbers from money, and used the real decimals of each currency. https://github.com/spree/spree/pull/14852
- 2026-11-24 (pull request, merged): "Every order sold in the market lost its" Deleting a market also changed old orders, so a delivered order lost its withdrawal period before the 14 days were over. Orders that were already damaged cannot be linked again, because the old id is gone. https://github.com/spree/spree/pull/15249

## pretix/pretix
pretix, a ticket shop for events, written in Python. License: AGPL-3.0 with additional terms.

**Limits of this example:** Each event has one currency, so there is no price for each country. Its tax rules cover events and mostly European cases. The money columns that we read keep two decimals, so currencies with three do not fit.

**Code and documents:**
- Each ticket in an order stores its own tax rate, code and amount. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/orders.py#L2789-L2808
- Tax rules are a list of data that is compared with the buyer's address and the type of buyer. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/tax.py#L547-L563
- One function rounds money with the number of decimals of the currency. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/decimal.py#L27-L33
- The rounding rule is a named choice, for each line or for the sum of each tax rate. The other choices correct single lines so that the sum is right. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/services/pricing.py#L223-L232
- The order stores the buyer's language, and emails use it, also when a member of staff with another language sends them. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/models/orders.py#L1396-L1400
- The program texts use the usual translation files. Texts that organisers write need their own fields for each language. https://github.com/pretix/pretix/blob/8dcb625506a1/doc/development/implementation/i18n.rst#L4-L11

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-25 (pull request, merged): "because that's the decision that was made for the receipt and there is no turning back" A sale made without a connection keeps the tax rate that was printed for the customer, even if the rule has changed on the server since then. https://github.com/pretix/pretix/pull/6718
- 2025-06-30 (pull request, merged): "having just one tax rate to used for all kinds of things is problematic" One default tax rate worked for some countries. The author gives cases in Germany where payment fees and cancellation fees are treated differently. https://github.com/pretix/pretix/pull/4962

## woocommerce/woocommerce
WooCommerce, a widely used shop plugin for WordPress. It chose one currency for each shop, and leaves more to extensions. License: GPL-3.0.

**Limits of this example:** The code allows extensions to change the currency, so orders in other currencies do exist, but the core rounds with the shop's own setting. The faults below are the result. The first two repairs were still open when we checked.

**Code and documents:**
- The shop has one currency setting, with a place where an extension can change the answer. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/includes/wc-core-functions.php#L494-L496
- Each order still stores its own currency code. This small step makes later growth possible. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/includes/abstracts/abstract-wc-order.php#L1048-L1053
- The order total is rounded with the decimals of the shop, not of the order's currency. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/includes/abstracts/abstract-wc-order.php#L1166-L1177

**What the authors wrote** (the part after the quote is our reading):
- 2026-10-27 (pull request, still open): "On a JPY store, a USD order charged $9.75 refunds $9.75; trunk asks the gateway for $10." This open pull request describes the current fault. A shop in yen has no decimals, so a refund of an order in dollars asks for 10 when the customer paid 9.75. https://github.com/woocommerce/woocommerce/pull/70298
- 2026-12-21 (pull request, still open): "recalculating or updating the order dropped the cents and overwrote the stored total" Another open pull request for the same cause. The number of decimals must come from the order's currency. https://github.com/woocommerce/woocommerce/pull/72488
- 2026-10-27 (pull request, merged): "Those are different units added together under the store's symbol, and no exchange rate makes that number right." The history of a customer now shows one total for each currency, and converts nothing. This was merged and replaced an earlier attempt (68532). Shops with the old order storage or an older copy of the template still see one sum. https://github.com/woocommerce/woocommerce/pull/69457

## Lessons
- Store currency, exact amounts and tax in each order from the first sale. WooCommerce does this with one currency too, and it costs almost nothing.
- Have one setting for "price includes tax" and make every calculation read it. In Spree, a setting that nothing used led to wrong prices at checkout.
- Test refunds as carefully as payments. In WooCommerce, the order kept its currency code, but the refund used the decimals of the shop.
- Copy, do not link, what an order needs later. A link to a market or tax rate breaks when somebody deletes it.
- Test with yen and with a decimal comma. Both show faults that dollars never show.
- The language of an order belongs to the buyer, not to the member of staff who opens it.
- Translation is the visible part. In these projects the expensive faults were in rounding, tax and old orders.

## What this does not show
This is not legal or tax advice. The advice on refund limits, left-over units, buyers without tax and the units of a payment service is ours. The example of Stripe is from its documentation on currencies. The advice on choosing the first country, addresses, names, search engines, caches and an unavailable tax service is ours or comes from public guides, and these projects do not prove it. We found no measured effect of local prices or languages on sales. Paying out and bookkeeping in several currencies are not covered.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/sell-in-more-countries/
