# 0002: we do not split the database

**Date:** 5 October 2027 · **Status:** decided · **Decided by:** Daniel Fernandes

## Situation

For Black Friday we expect 2,000 requests per second. A proposal says that orders should be split over four databases. With the cache about 138 requests per second reach the database, 40 of which change something. The orders of a year are 11 GB.

## Decision

We keep one PostgreSQL. We put a cache and a queue in front of it.

## What it costs us

- The largest machine is a limit one day.
- One database is one place that can fail. Module 12 adds a copy for that.
- If we must split later, we do it with more data than today. To make that easier, new order numbers already contain a bucket from 0 to 63, and the API sends them as text.

## We considered as well

- Four databases by customer: even work (31% on the busiest), but every question of management must ask all four, and Harish's team are three people.
- A read copy: not needed for 138 per second. The next step if reports begin to disturb.

## When we would decide differently

More than 2,000 changes per second over an hour, more than 2 TB, or when the largest machine is used at more than 60 percent on a normal day.
