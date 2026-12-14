# Журнал рев'ю

## ЛР3

- https://github.com/NazariiTerenchuk/engineering-culture-2026-N.T/pull/15
  Найважливіша знахідка: для безкоштовної національної доставки повторно використовується константа `LOCAL_DELIVERY_FEE`, хоча окрема `FREE_DELIVERY_FEE = 0` краще передає бізнес-правило; також запропоновано задокументувати ігнорування непозитивних `quantity`/`price` і fallback регіону на міжнародний тариф.

- https://github.com/Sque1ze/department-helpdesk/pull/20
  Найважливіша знахідка: будь-яке невідоме значення `region` мовчки тарифікується як міжнародна доставка без документації fallback; також запропоновано спростити guard clause у `_calculate_subtotal` та прояснити порядок елементів кортежу в `CUSTOMER_DISCOUNTS`.

Власний PR рефакторингу (https://github.com/arsenii5-71832/engineering-culture-2026/pull/15) був відкритий понад тиждень; зауважень від одногрупників не надійшло, тому PR змержено без додаткових правок.
