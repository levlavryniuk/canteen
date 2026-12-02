# Product definition

Canteen is a pre-order service for a campus canteen. Students pick an item from the day's menu and order before they arrive, so the kitchen can start cooking before the queue forms. The users are students, who view the menu and place orders, and kitchen staff, who read the list of orders. The application was written for this assignment and is not reused from another course.

## Entities

- Menu item: a fixed list in the service (soup, sandwich, salad, coffee, tea).
- Order: an id, the item, and the pod that took it.
- Canteen: the name shown on the menu, set through configuration.

## What breaks if it is down for an hour

Lunch is the busy hour. If ordering is down then, students go back to queuing at the counter and the kitchen loses the head start the app gives it. Orders already placed can't be read by the kitchen. Students who see the app fail twice tend to stop using it, so a lunch-hour outage also costs orders the next day. That is why the service runs as two replicas on separate nodes with health checks.

## Operations implemented

1. `GET /health`: used by the Kubernetes probes and by the failover measurement.
2. `GET /menu`: the read path. It shows the canteen name from the ConfigMap.
3. `POST /orders` and `GET /orders`: the write path, protected by a token from a Secret.
