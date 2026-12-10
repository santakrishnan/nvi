# GTM-MXQ3M2 tag inventory

Generated from the default-workspace export dated 2026-12-09 21:46. One row per tag (118). "Fires on" is the trigger type: **data layer event** meets the NV standard; **DOM / click** and **page / URL** are what the standard calls temporary legacy accommodations.

| Tag | Type | GA4 event | Fires on | Consent setting | Firing triggers |
|---|---|---|---|---|---|
| Microsoft - Clarity | Clarity |  | built-in | requires analytics_storage | Initialization - All Pages (built-in) |
| Ad - Conversion Linker | Conversion linker |  | page / URL | no additional | PV - All Pages; PV - Scheduler - dataLayer Event |
| Ad - Bing - UET Tag | Custom HTML |  | page / URL | requires ad_storage | PV - All Pages - EGW Domain |
| Ad - FB Pixel - Exam Scheduled (Rise) | Custom HTML |  | data layer event | requires ad_storage | PV - Scheduler - dataLayer Event - Confirmation Page |
| Ad - Google - gclid Cookie | Custom HTML |  | page / URL | requires ad_storage | PV - All Pages |
| Ad - Movable Ink Pixel | Custom HTML |  | page / URL | requires ad_storage | PV - PDPs and PLPs; PV - Scheduler - dataLayer Event - Confirmation Page; PV - Order Confirmation - DOM Ready; PV - Homepage - DOM Ready; PV - Locator |
| Bing Ads - Enhanced Conversions Script | Custom HTML |  | page / URL | requires ad_storage | All pages |
| Content - Exam Confirmation - Hide Patient Form CTA | Custom HTML |  | page / URL | requires functionality_storage | PV - Scheduler - dataLayer Event - Confirmation Page; PV - Scheduler - Reschedule Confirmation |
| Content - Hurricane Banner | Custom HTML |  | none (never fires) | requires functionality_storage |  |
| Content - PDP VTO Creation Image | Custom HTML |  | page / URL | requires functionality_storage | PV - PDP - DOM Ready |
| Content - PPC Eye Exam 1 Hero | Custom HTML |  | page / URL | requires functionality_storage | PV - PPC - Eye Exam 1 |
| Content - See Price in Cart - Hide Messaging | Custom HTML |  | page / URL | requires functionality_storage | PV - PDP - DOM Ready; PV - PLP - All Eyeglasses - DOM Ready; PV - PLP - All Sunglasses - DOM Ready; PV - Site Search Results - DOM Ready; PV -Favorites - DOM Ready; PV - 2nd Pair Upsell - DOM Ready |
| Content - Store Pages - Spanish - English Warning | Custom HTML |  | page / URL | requires functionality_storage | PV - Store Page - Spanish |
| Content - Verint Footer Feedback | Custom HTML |  | page / URL | requires analytics_storage | PV - All Pages |
| Content - Verint Surveys - All Pages | Custom HTML |  | page / URL | requires analytics_storage | PV - All Pages |
| Cookie form variable keeper | Custom HTML |  | DOM / click | requires analytics_storage | Exam form fill trigger - Yes; Exam form fill trigger - No |
| Optimizely | Custom HTML |  | built-in | requires analytics_storage,personalization_storage | All Pages (built-in) |
| PV - Browsing Behavior | Custom HTML |  | none (never fires) | requires analytics_storage |  |
| Speed - DNS Prefetch | Custom HTML |  | page / URL | requires analytics_storage | All pages |
| cHTML - CookieExamType | Custom HTML |  | DOM / click | not set | examType Cookie |
| IR - CM360 - Ecom - Add to Cart | Floodlight counter |  | data layer event | requires ad_storage | Add to Cart |
| IR - CM360 - Ecom - Checkout Confirmation | Floodlight counter |  | page / URL | requires ad_storage | PV - Order Confirmation - DOM Ready |
| IR - CM360 - Exam Schedule Start | Floodlight counter |  | data layer event | requires ad_storage | PV - Scheduler - dataLayer Event - Start Scheduler |
| IR - CM360 - PDP View | Floodlight counter |  | data layer event | requires ad_storage | Ecom - productDetail |
| IR - CM360 - Remarketing Unique | Floodlight counter |  | page / URL | requires ad_storage | PV - All Pages - EGW Domain |
| IR - CM360 - Scheduled Exam Conversion Action | Floodlight counter |  | data layer event | requires ad_storage | PV - Scheduler - dataLayer Event - Confirmation Page |
| IR - CM360 - Ecom - Purchase | Floodlight sales |  | data layer event | requires ad_storage | Ecom - purchase |
| Ecom - Add to Cart (GA4) | GA4 event | add_to_cart | data layer event | no additional | Ecom - addToCart |
| Ecom - Purchase (GA4) | GA4 event | purchase | data layer event | no additional | Ecom - purchase |
| Ecom - Remove From Cart (GA4) | GA4 event | remove_from_cart | data layer event | no additional | Ecom - removeFromCart |
| Ecom - Select Item (GA4) | GA4 event | select_item | data layer event | no additional | Ecom - productClick |
| Ecom - View Item (GA4) | GA4 event | view_item | data layer event | no additional | Ecom - productDetail |
| Ecom - View Item List | GA4 event | view_item_list | data layer event | no additional | Ecom - productImpression |
| Event - Account - Create Account (GA4) | GA4 event | create_account | DOM / click | no additional | PV - Create Account Success; Form Submit - Post-Checkout Create Account |
| Event - Account - Forgot Password (GA4) | GA4 event | forgot_password_click | DOM / click | no additional | Click - Forgot Password |
| Event - Account - Sign-in Attempt (GA4) | GA4 event | sign_in_attempt | DOM / click | no additional | Form Submit - Sign-in Attempt |
| Event - Account - Sign-in Failed (GA4) | GA4 event | sign_in_failed | page / URL | no additional | PV - Sign-in Failed |
| Event - Checkout - Add to Cart (GA4) | GA4 event | add_to_cart | data layer event | no additional | Add to Cart |
| Event - Checkout - Clicks (GA4) | GA4 event | checkout_click | DOM / click | no additional | Event - Bad Address Alert; Click - Checkout - Complete Order Button; Click - Checkout - Continue Button - from shipping; Click - Checkout - Credit Card Option; Click - Checkout - Edit Link; Click - Checkout - Expedited Shipping Option; Click - Checkout - Free Shipping Option; Click - Checkout - PayPal Option; Click - Checkout - Quantity Dropbox; Click - Checkout - Same as Shipping Checkbox; Click - Checkout - Sign In; Click - Checkout - RX Validation Tooltip; Click - Checkout - Continue Button - from rx step; Event - Bad Address Alert - Form Submit |
| Event - Checkout - Guest Checkout (GA4) | GA4 event | guest_checkout_start | DOM / click | no additional | Form Submit - Guest Checkout Start |
| Event - Checkout - Order Confirmation (GA4) | GA4 event | checkout_confirmation | page / URL | no additional | PV - Order Confirmation - DOM Ready |
| Event - Checkout - Pageviews (GA4) | GA4 event | checkout_pageviews | page / URL | no additional | PV - Order Confirmation - DOM Ready; PV - Checkout - Pageviews |
| Event - Click - Phone Number Click (GA4) | GA4 event | phone_number_click | DOM / click | no additional | Click - Phone Number |
| Event - Customer Care - Form Submit (GA4) | GA4 event | customer_form_submit | DOM / click | no additional | Form - Customer Care Form |
| Event - Find a Store - All (GA4) | GA4 event | find_a_store | mixed | no additional | Event - Find a Store - CTA Click; Event - Find a Store - Form Submit; Click - Store Page - Find a Store - Content |
| Event - Find a Store - CTA Click - Updated (GA4) | GA4 event | find_a_store_click | DOM / click | no additional | Event - Find a Store - CTA Click |
| Event - Find a Store - Form Submit - Updated (GA4) | GA4 event | find_a_store_submit | data layer event | no additional | Event - Find a Store - Form Submit |
| Event - Home - Campaign CTA - Clicks (GA4) | GA4 event | campaign_click | DOM / click | no additional | Click - Homepage - Campaign |
| Event - Home - Hero CTA - Clicks (GA4) | GA4 event | hero_image_click | DOM / click | no additional | Click - Home Hero CTA |
| Event - Home - Prodstory CTA - Clicks (GA4) | GA4 event | prodstory_click | DOM / click | no additional | Click - Homepage - Prodstory |
| Event - LW - Completion (GA4) | GA4 event | lens_wizard_completion | DOM / click | no additional | Form Submit - LW - Completion |
| Event - LW - Pageviews (GA4) | GA4 event | lenswizard_pageviews | DOM / click | no additional | Form Submit - LW - Completion; PV - Lens Wizard Pages |
| Event - Locator - Clicks (GA4) | GA4 event | locator_click | DOM / click | no additional | Click - Locator Events (Yext) |
| Event - Main Nav - Clicks (GA4) | GA4 event | main_nav_click | DOM / click | no additional | Click - Main Nav |
| Event - PDP - Clicks (GA4) | GA4 event | pdp_click | mixed | no additional | Click - PDP - Find a Store; Click - LW - Add Frame to Cart; Click - PDP - Add to Favorites; Click - PDP - Color Swatch; Click - PDP - Pricing Modal; Click - PDP - Print; Click - PDP - Zoom; Click - PDP - CL - Add to Cart; Add to Cart |
| Event - PLP - Click Events (GA4) | GA4 event | plp_click | DOM / click | no additional | Click - PLP - Add to Favorites |
| Event - PLP - Click to PDP (GA4) | GA4 event | plp_to_pdp_click | DOM / click | no additional | PLP - Click to PDP |
| Event - Scheduler - Add Exam Button (GA4) | GA4 event | add_exam_click | DOM / click | no additional | Click - Scheduler - Add Exam Button |
| Event - Scheduler - Additional Exam Button (GA4) | GA4 event | scheduler_additional_exam_click | DOM / click | no additional | Click - Scheduler - Schedule Additional Exam |
| Event - Scheduler - CTA Buttons (GA4) | GA4 event | scheduler_cta_click | DOM / click | no additional | schedulerCtaButtons |
| Event - Scheduler - Click on DateTime (GA4) | GA4 event | date_time_click | DOM / click | no additional | Event - Scheduler - Date Selection; Click - Scheduler - Time Selection |
| Event - Scheduler - Exam Confirmation (GA4) | GA4 event | scheduler_exam_confirmation | data layer event | no additional | PV - Scheduler - dataLayer Event - Confirmation Page |
| Event - Scheduler - Exam Start (GA4) | GA4 event | scheduler_exam_start | data layer event | no additional | PV - Scheduler - dataLayer Event - Start Scheduler |
| Event - Scheduler - Exit Popup Interaction (GA4) | GA4 event | exit_popup_interaction | DOM / click | no additional | Click - Scheduler - Exit Popup Interaction |
| Event - Scheduler - Exit Popup View (GA4) | GA4 event | exit_popup_view | data layer event | no additional | Event - Scheduler - Exit Popup View |
| Event - Scheduler - Rescheduled Exam Confirmation (GA4) | GA4 event | reschedule_exam_confirmation | page / URL | no additional | PV - Scheduler - Reschedule Confirmation |
| Event - Scheduler - Rescheduled Exam Start (GA4) | GA4 event | reschedule_exam_start | page / URL | no additional | PV - Scheduler - Reschedule Start |
| Event - Scheduler - Sign-in (GA4) | GA4 event | scheduler_signin | DOM / click | no additional | Click - Scheduler - Sign-in Link Click; PV - Scheduler - Sign-in Success |
| Event - Site Search (GA4) | GA4 event | site_search | page / URL | no additional | PV - Site Search Results - DOM Ready |
| Event - Store Page - Clicks (GA4) | GA4 event | store_page_click | DOM / click | no additional | Click - Phone Number; Click - Store Page - Schedule Exam Button; Click - Store Page - Get Directions Button; Click - Store Page - Find Exam Times |
| Event - Store Page - Find a Store - in Content (GA4) | GA4 event | store_page_find_a_store_click | DOM / click | no additional | Click - Store Page - Find a Store - Content |
| Event - Store Page - Pageview (GA4) | GA4 event | store_pageviews | page / URL | no additional | PV - Store Pages - DOM Ready |
| Event - Store Page - Sublease Popup (GA4) | GA4 event | store_sublease_popup | DOM / click | no additional | Click - Store Page - Sublease Popup |
| Event - VTO Click | GA4 event | virtual_try_on_click | DOM / click | no additional | VTO Button Click – PDP |
| GA4 Event - EE / Begin Checkout | GA4 event | begin_checkout | data layer event | no additional | CE - checkout / Add Shipping Info |
| GA4 Event - Scheduler / Patient Info | GA4 event | scheduler_exam_review | data layer event | not set | CE - schedulerPageChange / Patient Info |
| Insurance | GA4 event | {{Event}} | data layer event | not set | Insurance |
| PV - All Pages (GA4) | GA4 event | page_view | page / URL | no additional | PV - All Pages |
| PV - Checkout - Pageviews (GA4) | GA4 event | page_view | page / URL | no additional | PV - Checkout Pageviews |
| PV - Scheduler - Pageviews (GA4) | GA4 event | scheduler_pageviews | data layer event | no additional | PV - Scheduler - dataLayer Event; PV - Scheduler - dataLayer Event - Staging |
| Ad - Google - Add to Cart | Google Ads conversion |  | data layer event | no additional | Add to Cart |
| Ad - Google - Exam Schedule Start | Google Ads conversion |  | data layer event | no additional | PV - Scheduler - dataLayer Event - Start Scheduler |
| Ad - Google - PDP View | Google Ads conversion |  | data layer event | no additional | Ecom - productDetail |
| Ad - Google - Schedule Exam Conversion Action - MCC | Google Ads conversion |  | data layer event | no additional | PV - Scheduler - dataLayer Event - Confirmation Page |
| Google Tag - DC-9119832 | Google tag |  | built-in | no additional | Initialization - All Pages (built-in) |
| PV - Configuration (GA4) | Google tag |  | built-in | no additional | Initialization - All Pages (built-in) |
| Ad - FB Pixel - Add to Cart - IR | Meta Pixel |  | data layer event | requires ad_storage | Add to Cart |
| Ad - FB Pixel - All Pages - IR | Meta Pixel |  | page / URL | requires ad_storage | PV - All Pages - EGW Domain |
| Ad - FB Pixel - Exam Scheduled - IR | Meta Pixel |  | data layer event | not set | PV - Scheduler - dataLayer Event - Confirmation Page |
| Ad - FB Pixel - Purchase - IR | Meta Pixel |  | data layer event | requires ad_storage | Ecom - purchase |
| Ad - FB Pixel - ViewContent - IR | Meta Pixel |  | data layer event | requires ad_storage | Ecom - productDetail |
| Ad - Bing - Add To Cart | Microsoft UET |  | data layer event | no additional | Add to Cart |
| Ad - Bing - Exam Schedule Start | Microsoft UET |  | data layer event | no additional | PV - Scheduler - dataLayer Event - Start Scheduler |
| Event - Account - Sign-in Failed(Microsoft UET) | Microsoft UET |  | page / URL | no additional | PV - Sign-in Failed |
| Event - Checkout - Add to Cart(Microsoft UET) | Microsoft UET |  | data layer event | no additional | Add to Cart |
| Event - Checkout - Clicks(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Event - Bad Address Alert; Click - Checkout - Check Out Now Button; Click - Checkout - Complete Order Button; Click - Checkout - Continue Button - from shipping; Click - Checkout - Credit Card Option; Click - Checkout - Edit Link; Click - Checkout - Expedited Shipping Option; Click - Checkout - Forgot Password; Click - Checkout - Free Shipping Option; Click - Checkout - Guest Checkout; Click - Checkout - PayPal Option; Click - Checkout - Quantity Dropbox; Click - Checkout - Same as Shipping Checkbox; Click - Checkout - Sign In; Click - Checkout - RX Validation Tooltip; Click - Checkout - Continue Button - from rx step; Event - Bad Address Alert - Form Submit |
| Event - Click - Phone Number Click(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - Phone Number |
| Event - Create VTO(Microsoft UET) | Microsoft UET |  | data layer event | no additional | Event - Create VTO |
| Event - Find a Store - CTA Click - Updated(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Event - Find a Store - CTA Click |
| Event - Find a Store - Form Submit - Updated(Microsoft UET) | Microsoft UET |  | data layer event | no additional | Event - Find a Store - Form Submit |
| Event - Home - Hero CTA - Clicks(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - Home Hero CTA |
| Event - Main Nav - Clicks(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - Main Nav |
| Event - PLP - Click Events(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - PLP - Add to Favorites |
| Event - PLP - Click to PDP(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | PLP - Click to PDP |
| Event - Scheduler - Add Exam Button(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - Scheduler - Add Exam Button |
| Event - Scheduler - CTA Buttons(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | schedulerCtaButtons |
| Event - Scheduler - Click on DateTime(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Event - Scheduler - Date Selection; Click - Scheduler - Time Selection |
| Event - Scheduler - Exit Popup View(Microsoft UET) | Microsoft UET |  | data layer event | no additional | Event - Scheduler - Exit Popup View |
| Event - Scheduler - Rescheduled Exam Confirmation(Microsoft UET) | Microsoft UET |  | page / URL | no additional | PV - Scheduler - Reschedule Confirmation |
| Event - Scheduler - Rescheduled Exam Start(Microsoft UET) | Microsoft UET |  | page / URL | no additional | PV - Scheduler - Reschedule Start |
| Event - Store Page - Find a Store - in Content(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Click - Store Page - Find a Store - Content |
| Event - VTO Get Started(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Event - VTO Get Started |
| Event - VTO Toggle(Microsoft UET) | Microsoft UET |  | DOM / click | no additional | Event - VTO Toggle |
| Ad - Pinterest - Add to Cart | Pinterest |  | data layer event | requires ad_storage | Add to Cart |
| Ad - Pinterest - Ecom - Purchase | Pinterest |  | data layer event | requires ad_storage | Ecom - purchase |
| Ad - Pinterest - Scheduled Exam Confirmation | Pinterest |  | data layer event | requires ad_storage | PV - Scheduler - dataLayer Event - Confirmation Page |
| Ad - Pinterest - Universal | Pinterest |  | page / URL | requires ad_storage | PV - All Pages - EGW Domain |
| Ad - TikTok - Universal | TikTok |  | page / URL | requires ad_storage | All pages |
