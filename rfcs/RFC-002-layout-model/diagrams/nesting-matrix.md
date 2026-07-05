# Legal container nesting (summary)

| Parent kind | Child flow | Child absolute | Child overlay | Child grid | Child flex |
|-------------|------------|----------------|---------------|------------|------------|
| absolute | ✓ | ✓ | ✓ | ✓ | ✓ |
| flow | ✓ | ✓ | ✗ | ✓ | ✓ |
| overlay | ✗ | ✓ | ✗ | ✗ | ✗ |
| grid | ✓ | ✓ | ✗ | ✓ | ✓ |
| flex | ✓ | ✓ | ✗ | ✓ | ✓ |

✗ = MUST NOT nest (validation error `LAYOUT_INVALID_NESTING`).

Overlay containers hold overlay-participating elements only. Flow containers MUST NOT contain overlay containers.
