# Network plan

## Addresses

*Choose them once for the whole company. No street may exist twice.*

| Place | Street | How many | For |
|---|---|---|---|
| Office Pune | 192.168.10.0/24 | 256 | |
| Cloud, all | 10.20.0.0/16 | 65,536 | |
| Cloud, public | | | what customers may see |
| Cloud, private | | | everything else |

## Doors

*Everything that is not here is closed.*

| From | To | Port | Why | Who asked for it | Until |
|---|---|---|---|---|---|
| everybody | web | 443 | the shop | | |
| web | db | 5432 | orders | | |

## Tests

*Also check what must **not** work.*

| Try | Should be |
|---|---|
| web → db:5432 | works |
| internet → db:5432 | does not work |
