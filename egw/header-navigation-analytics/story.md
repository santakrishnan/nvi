# Story: Instrument all header and navigation interactions with a consistent event schema

| Field | Value |
|---|---|
| Brand / site | Eyeglass World (www.eyeglassworld.com) |
| Area | Global header, desktop mega-menu, mobile navigation drawer |
| Persona | Magnus Product Owner |
| Event dictionary | [EGW Redesign Analytics Implementation](./EGW%20Redesign%20Analytics%20Implementation.xlsx) (sheet "Event Dictionary") |
| Design | [Figma: EGW Design Production](https://www.figma.com/design/6rNEyUcB8NlklIfpiHv77M/EGW---Design-Production?node-id=0-1&p=f&t=BGd19mecHhAQbmw7-0) |
| Live audit | [Live audit and gap report](./live-audit-report.md) |
| Developer contract | [Data layer contract](./datalayer-spec.md) |

## Description

As the Magnus Product Owner, I want every header, navigation and interaction tracked with a consistent, documented event schema on desktop and mobile, so that we can establish baselines before launch and measure whether the redesign improves how customers reach key tasks.

## Acceptance criteria

### AC1: Desktop menu opens
- **Given** I am at a desktop width
- **When** I open the "Shop" menu
- **Then** a `nav_menu_open` event fires once with menu `shop`, the trigger used and device `desktop`

### AC2: Menu link click
- **Given** the "Shop" menu is open
- **When** I select "Cat Eye" under "Shape"
- **Then** a `nav_menu_link_click` event fires with menu `shop`, group `shape`, label `Cat Eye` and the destination URL

### AC3: Menu call to action
- **Given** the "Brands" menu is open
- **When** I select "Shop all brands"
- **Then** a `nav_menu_cta_click` event fires with menu `brands` and label `Shop all brands`

### AC4: Brand logo versus list
- **Given** the "Brands" menu is open
- **When** I select the Nike logo
- **Then** a `nav_brand_click` event fires with brand `nike` and source `logo`
- **And** selecting "Adidas" in the All Brands list fires it with source `list`

### AC5: Primary link without a menu
- **Given** I select "Schedule Exam" and it navigates directly
- **Then** a `nav_primary_click` event fires with label `schedule_exam`
- **And** no `nav_menu_open` event fires

### AC6: Mobile menu open and close
- **Given** I am at a mobile width
- **When** I open and then close the menu
- **Then** `nav_mobile_menu_toggle` fires with state `open` and then state `close`

### AC7: Mobile drill-down
- **Given** the mobile menu is open
- **When** I tap "Shop" and then the back chevron
- **Then** `nav_mobile_level_open` fires with label `shop`
- **And** `nav_mobile_back` fires with from_label `shop`

### AC8: Utility icons
- **Given** I am signed out
- **When** I select the account icon
- **Then** `nav_utility_click` fires with icon `account` and auth_state `signed_out`

### AC9: Search
- **Given** I open search and submit "aviator"
- **Then** `nav_search_open` fires on open
- **And** `nav_search_submit` fires with term_length `7`
- **And** the search term itself is not sent in the event

### AC10: Nearest store
- **Given** the mobile menu is open and a nearest store is shown
- **Then** `nav_nearest_store_view` fires once per menu open with state `card`
- **And** tapping the card fires `nav_nearest_store_click` with the store_id

### AC11: Location permission result
- **Given** I am asked for location access
- **When** I allow, deny or dismiss the prompt
- **Then** `nav_location_permission` fires with result `granted`, `denied` or `dismissed`

## Open items found while auditing (see report)

1. The story says `nav_mobile_menu_toggle` (AC6) while the event dictionary says `nav_mobile_menu_click`. Recommendation: keep `nav_mobile_menu_toggle` and update the sheet.
2. The story names "Shop" as a menu; the live header menus are Glasses, Sunglasses, Contact Lenses, Offers, Brands and Eye Exams. Confirm the final menu keys from Figma.
3. AC4 needs brand logos in the Brands menu. The live Brands menu is a text list only, so `source = logo` cannot be tested until the redesign ships.
4. AC5 says "Schedule Exam"; the live button says "Book Exam". Labels should be stable snake_case keys (`schedule_exam`), not visible text.
5. AC10 needs a nearest-store card in the mobile menu. The live mobile menu has none today.
6. The story calls the spreadsheet "EGW Redesign Header, Navigation and Footer Analytics Implementation"; the attached event dictionary is titled "EGW Redesign Analytics Implementation". Confirm they are the same file.
