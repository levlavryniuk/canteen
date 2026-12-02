# Product definition

**Product:** Canteen, a pre-order service for a campus canteen. Students choose an item from the day's menu and place an order before they arrive, so the kitchen can start before the queue forms.

**Users:** students (view menu, place orders) and kitchen staff (view the list of orders).

**Application:** written for this project. There is no reused course work.

## Entities

- Menu item: a fixed list in the service (soup, sandwich, salad, coffee).
- Order: id, item, and the pod that took it.
- Canteen: the name shown on the menu, set through configuration.

## What breaks if it is down for an hour

Lunch is the busy hour. If ordering is down during it, students queue at the counter again, the kitchen loses the head start it was meant to get, and orders already placed cannot be read by the kitchen. Students who see the app fail twice stop using it, so a lunch-hour outage also costs the next day's orders. That is why the service runs as two replicas on separate nodes with health checks.

## Operations implemented

1. `GET /health`: used by Kubernetes probes and by the failover measurement.
2. `GET /menu`: read path, shows configuration (ConfigMap).
3. `POST /orders` and `GET /orders`: write path, protected by a token (Secret).
