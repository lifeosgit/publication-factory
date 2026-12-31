# Dot Project Controller · Local preview

**Before** · You give three people a photo of a bowl. Each asks what to write. A size appears in an ad before anyone measures it.

**After** · “Make a card and a Facebook draft for this blue bowl.” One card supplies the facts for the caption, design brief and channel draft. The answer reads **Blue bowl. Size unknown.** Nothing is posted. If you add “16 cm across”, correct the card once and refresh only its affected drafts.

For a first draft, use [Dot Start](../Dot-Start.md) by itself. Pick [Treasures](../Treasures.md) for a full batch. [Other products](../PORTFOLIO.md) work independently too. The connected example below needs a host. A file in a chat supplies instructions and cannot monitor other chats.

## Who asks whom

The Controller owns one request from start to finish. An authorized service chooses its own steps within that request. Each specialist answers the service that asked. Peers exchange approved references. They cannot change one another's instructions.

```mermaid
flowchart TD
  C["Dot Project Controller"] --> T["Treasures"]
  T --> K["Item card"]
  T --> M["Content Factory"]
  T --> P["Publication Factory"]
  K --> W["Copywriter"]
  K --> B["Art director"]
  K --> D["Designer"]
  P --> F["Facebook editor"]
  W -. caption .-> B
  B -. brief .-> D
  K -. facts .-> M
  K -. facts .-> F
  M -. material .-> F
```

Solid arrows show who assigns work. Each result travels back along its own path. Dotted arrows show checked inputs. The designer waits for the brief. The editor receives the approved item facts and creative references. The editor has no publishing authority. Item, lot and channel listing keep different IDs. The example roles are fixtures. They do not establish installed services or an active Facebook connection.

## Try the connected example locally

From a trusted checkout with Python 3.11 or later, an assistant with file tools can run

```sh
python3 -I -B controller/example.py
python3 -m unittest discover -s tests -p test_beacon.py
```

[The example](example.py) uses eight fictional assignments. Its local functions stand in for specialists, including a layout description. No image is generated. One root result reaches REVIEW. The example never stores a project, invokes a model or posts. The dependency order is the order of completed work. The service plan specifies the callers before any specialist starts. The [unpacker](Unpack.md) is optional and separate from orchestration.

## Host integration

[beacon.py](beacon.py) implements one short wake-up. Connect it to the existing authorized event source and project store. There is no installed daemon, hook, schedule or additional register. A supported host can notify the same entry point after a manual request, event, due checkpoint or existing scheduled check. Use an indexed queue or notifications. Do not load every project or wake every model.

| Boundary | Host responsibility |
| --- | --- |
| Intake | Resolve intent, project aliases, account, current revision, output owner, active leases and original authorization. A simple question needs no work graph. A standalone draft needs no Controller. |
| Service plan | The root grants an outcome to a service. Let each authorized service supply its own immediate children. Freeze the combined plan before execution. Independently verify grants against a trusted policy source, including every ancestor, work ID, read scope, tool, version, allowed consumer and test. Never construct production grants from the request as the fictional fixture does. |
| Queue and tools | The existing queue owner exposes a cursor for due work. The capability provider checks the installed entry, launcher, stack requirements, account and available version for this job. A missing service blocks its descendants. No model is needed to check an empty queue. |
| Dispatch | Check event and business operation across all triggers. Resolve conflicts or unknown effects at their destination first. Supply prior acceptance alone for a verified repeat, or a verified checkpoint plus complete original receipts for pending work. Recheck revisions. Atomically claim one revision and work key across competing wakes. |
| Inputs | Resolve only granted source references and checked outputs. Each shared input names its producer, work, revision, result and evidence. The recipient gains no authority over the producer. Keep aliases, private data and the full path in the host. A transcript or worker output never defines a grant. |
| Return | Bind the observed call and its original event and run to the exact child, parent, version, source, acceptance test, inputs and grant. Reopen the output, check quality independently and store the verified receipt once. A claim with an unknown result stays reserved until reconciled. |
| Finish | A service checks all required child proofs before returning. Only the root accepts the complete outcome, records delivery once and closes the chain. Keep gaps, timeouts, corrections and outstanding obligations. Use a linked successor operation for a correction. Confirm unchanged dependencies before reusing their results. |

### Adapter contract

- `wake(host)` calls `peek()` once. Return None only for a verified idle cursor. On work, `read(cursor)` supplies a consistent private snapshot. A stale or unreadable source requires reconciliation. An empty wake needs no job context. A nonempty wake checks a bounded plan and requests at most one draft execution.
- `pulse(snapshot)` checks the request against policy and prior evidence. Use [the synthetic structure](example.py) for field names. Validate specific permissions outside the helper. Role and work labels are canonical aliases. Version strings must be pinned by the host. Only registered services can have children. Cycles, multiple writers for an output and undeclared peer inputs fail validation. The operation fingerprint excludes trigger, event, run and observed availability, so a new run alone cannot justify a retry.
- `claim(cursor, packet)` must atomically verify the source and the original operation, occurrence, route, grant, attempt and work lease. Return None on conflict. `execute(lease, packet)` invokes a trusted private draft adapter with the minimal inputs. It must enforce read isolation, execution limits and cancellation. Never execute data as code. `verify_and_record(lease, observation)` checks the original attempt and returns a readback from the designated store. Reconcile an exception before another attempt. No timer, delivery or independent authentication is provided by this helper.
- On a service call, `delegation(packet, request, observed_grant)` extracts the checked path for the [proposal bridge](../skills/chat-to-project/references/Controller.md#delegation-through-a-service) or [worker checker](../skills/dot-workflow-builder/references/Dispatch.md#delegated-service-calls). Keep the full envelope at the host. Pass only the fields the target expects. Map the service and worker IDs to its declared schema. Grant Radar 0.1.0 accepts only direct Controller requests using `grant-radar/event-v2`. Keep the [pilot assignment](../skills/chat-to-project/references/Pilot.md#grant-radar-interface) separate. A proposal cannot grant release, publication or spending rights.
- IDLE ends a wake. READY is advisory. CHECKPOINT means a draft receipt was read back. HOLD calls for inspection. SKIP returns a previously accepted reference. REVIEW returns only top-level proofs for final acceptance. Use one canonical writer for each output. A verified receipt for another run is reusable only after the host checks that original call against its own records.
- Depth follows the work. The preview walks the graph iteratively. A snapshot allows 4,096 jobs, 8,192 sharing links, 16 immediate children and 16 peer inputs per job. Keep large batches in smaller verified groups with stable parent references. These limits bound metadata per check. Measure actual host bytes, model use, latency and cost separately.

### What still needs a connected trial

Prove identity and least access, interrupt after a real claim, restart against the same store, observe duplicate suppression across event sources, reconcile a timeout and read back one final delivery. Verify recovery of a service outage without blocking unrelated work. A local rehearsal and an installed file do not establish a running background service.
