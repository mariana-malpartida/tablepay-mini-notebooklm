# TablePay Onboarding Guide for Restaurant Teams

*Fictional product. All names, data and figures in this document are synthetic and for demonstration purposes only.*

## 1. What TablePay does

TablePay is an integrated payments platform for restaurant groups. It connects a handheld card terminal (the **TablePay Terminal**) with the restaurant's POS system and its bank accounts. Every payment closes the table in the POS automatically, reconciles itself at the end of the day, and adds customer data to the restaurant's dashboard.

A payment takes four steps:

1. **Open the bill.** The waiter enters the table number on the terminal and the POS bill appears, item by item.
2. **Split it the way the customer wants.** By equal parts, by items or by a custom amount. Large tables (20+ guests) can be split without manual calculations.
3. **Suggested tip.** The terminal shows the customer tip options (5%, 10%, 20%, round up, or a custom amount) in the customer's own language. The customer can also decline.
4. **Payment done.** The table closes in the POS on its own. The customer can scan a QR code to download their receipt and leave a review, or the waiter can print the receipt.

## 2. Three ways to take payments

Restaurants can use one mode per venue or combine them:

- **Pay at the table:** the waiter brings the terminal to the table, opens the POS bill and splits it as the customer wants. The table closes automatically.
- **Pay at the bar:** the POS sends the amount to the terminal. The customer taps or inserts their card, and the payment returns to the POS with the correct payment method and tip.
- **Order and pay:** the POS ordering app runs inside the TablePay Terminal, so the waiter takes the order and charges it from the same device.

## 3. Before you start: what the restaurant needs

- A compatible POS system with the **TablePay integration module** activated
- An **integration token** generated in the POS
- One or more **TablePay Terminals** (handheld devices)
- An internet connection: WiFi, plus the **4G SIM card included with each terminal** as backup
- A bank account in the European Union
- A **username and password** to log in to the terminals, plus a **4-digit PIN** for each staff member (usually the same as their POS PIN)
- Access to the **TablePay Hub**, the web dashboard (the URL is sent by email after signup)

### How to activate the integration module and get the integration token

Do this before the technical setup meeting. The integration module and the token are managed by the POS provider, not by TablePay, so the restaurant requests them directly:

1. **Contact your POS distributor** and ask them to activate the integration module. Depending on your current POS subscription, the distributor may charge an extra fee for it.
2. **Ask the distributor for the integration token** at the same time. The distributor owns this process and can generate it for you.
3. **If you already have the module active,** you can find the token yourself: on the POS server, open the POS services, go to the module integrations, and look for the API / HTTP token field.

Keep the token ready for the first meeting. The TablePay team needs it to connect the POS.

## 4. From signup to the first live payment

Onboarding happens in two meetings.

**Meeting 1: Technical setup (remote)**
1. The TablePay team connects remotely to the restaurant's POS and installs the **TablePay Connector**, a small agent that links the POS with TablePay.
2. The team validates the technical requirements (POS version, integration module, token, internet connection).
3. Rooms, tables and the product catalog are imported from the POS into TablePay.

**Meeting 2: Team training**
1. The restaurant team learns the four-step payment flow and the payment modes their venue will use.
2. Each staff member tries switching into a terminal with their own 4-digit PIN.
3. The team runs test payments before going live.

**Who should attend the training:** at least one manager and one waiter. If no waiter can attend, the manager attends and trains the rest of the team afterwards. Ideally, a district manager or supervisor also attends to reinforce daily use of the tool.

## 5. Daily operations

**Switching users on a terminal.** Each staff member switches into the terminal with their own **4-digit PIN**. This is usually the same PIN they use on the POS, and depending on the POS system, PINs can be imported directly from it. Each payment is recorded under the user who entered their PIN, so staff should always use their own.

**Seeing which waiter took which payment.** In the TablePay Hub, go to *Payments* and filter by staff member, venue or shift. Every transaction is traced to the employee who processed it.

**Exporting tips.** In the TablePay Hub, go to *Reports → Tips*, choose the date range and venue, and export to CSV. Tips can be viewed by waiter or by shift.

**End-of-day cash closing.** Card payments taken with TablePay are normally registered in the POS automatically with the correct payment method, so the restaurant closes the day in the POS as usual. The *Daily summary* in the TablePay Hub shows the total collected per venue, which should match the card total in the POS.

The two totals may not match when some TablePay payments were not registered in the POS. This happens for two reasons:
- **Connection problems:** the internet connection dropped or the payment exceeded the timeout, so it never reached the POS.
- **Single payments:** the waiter charged the customer outside of a table (an amount entered directly on the terminal, not linked to a POS bill). These payments are not attached to any table in the POS.

Before closing the day, find these payments in the TablePay Hub under *Payments* and register each one manually in the POS: on the POS screen, search for the table, close it and select **"Paid by: TablePay"** as the payment method. Once all of them are registered, the totals will match and the day can be closed as usual.

## 6. Your first week: what to expect

- **Faster table turnover:** waiters no longer walk back and forth to the POS to split bills, so tables free up sooner.
- **Happier customers:** groups no longer need to calculate splits among themselves after paying.
- **Less pressure on waiters:** splitting and closing bills is handled by the terminal.
- **More tips:** restaurants using suggested tips typically see tips grow significantly, up to four times more than before.
- **More reviews:** customers are invited to rate their visit right after paying, while the experience is fresh.
- **Valuable data:** the TablePay Hub shows sales, tips and reviews by venue, shift and waiter, plus customer consumption, average order value, visit times and how often customers return. This data helps managers make better decisions on staffing and menu, which supports revenue growth.

## 7. Common problems and how to fix them

| Problem | Likely cause | Fix |
|---|---|---|
| **The table is blocked when trying to pay** | Another waiter has the same table open on a different device (e.g. a POS tablet). | Close the table on the other device, then try again on the terminal. |
| **The table did not close after the payment** | The internet connection dropped during the payment. | Check the connection (the terminal switches to 4G automatically if WiFi fails). Refresh the table; if it is still open, contact support. |
| **The terminal cannot connect to the POS** | The integration token expired, usually after a POS software update or because the POS license expired. | Generate a new integration token in the POS and contact support to update it. Check that the POS license is active. |
| **The TablePay daily total doesn't match the POS** | Some payments didn't reach the POS (connection drop or timeout), or were single payments taken outside a table. | Find those payments in the TablePay Hub, then register each one manually in the POS: search for the table, close it and select "Paid by: TablePay". |
| **Table not found** | The table was never created in the POS room, or it was deleted. | Create the table in the POS, then ask support to resync / re-import the tables. |

## 8. Support

TablePay support is available **24/7 by phone and WhatsApp**. For connection or terminal problems, include the venue name, the terminal and the table number in your message so the team can resolve it quickly.