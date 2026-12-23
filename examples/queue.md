# Should we roll out the queue?

The company saw a shorter wait. Can it credit the new queue, and does that saving meet the rollout rule? This fictional trial is the [offline demo](../README.md#try-it-offline). You can read the whole example here.

## Original weekly note

A dashboard calls the new queue a success. Median waiting time for completed tickets fell from 12 minutes to 8. The draft proposes a company-wide rollout.

The staffing log shows a second operator joined on the day the queue changed. The rollout policy requires the abandonment rate to stay flat or fall. People who left before service were excluded from both waiting-time samples. Neither week has a count of abandoned tickets.

## The pilot leaves rollout undecided

### 1. Completed tickets

Among tickets that reached service, the median wait fell by four minutes, from 12 to 8.

### 2. Two changes at once

A second operator joined when the queue changed. We cannot separate their effects.

### 3. Missing arrivals

People who left early never entered either wait sample. Neither week counted them.

### 4. Rollout remains open

Even if the queue caused the full saving, the policy still requires abandonment to stay flat or fall. We cannot check that condition.

```mermaid
flowchart TD
  N1["Completed tickets"]
  N2["Two changes at once"]
  N1 -->|observed saving| N2
  N3["Missing arrivals"]
  N4["Rollout remains open"]
  N2 -->|cause uncertain| N4
  N3 -->|criterion untested| N4
```

## Follow-up on section 3

**Why can the median miss abandonments?**

An arrival who leaves before service has no completed ticket. The median over completed tickets can therefore fall even while a larger fraction of arrivals gives up.

## Replay this example

Use [the weekly note alone](queue-input.md) as input. The [replay adapter](replay.py) supplies fixed responses for the guide, the follow-up and a simulated reader. The reader recovers four of five steps. They remember that the counts are missing but miss why completed tickets exclude some arrivals. That deliberate omission shows how the evaluator flags a gap in understanding.
