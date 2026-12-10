> 项目所有：首次播种后由项目维护；后续升级保留修改与删除，不覆盖本文件。

# Hardware and Real-Time Contracts

Replace every placeholder with a verified constraint.

- Protected pins/peripherals/DMA/clock setup: `<HARDWARE_RESOURCES>`
- Flash/EEPROM/NVM layout and erase constraints: `<PERSISTENCE_CONTRACTS>`
- ISR bounded-work rules and forbidden operations: `<ISR_CONTRACTS>`
- Shared state, interrupt masking and concurrency rules: `<CONCURRENCY_CONTRACTS>`
- Protocol/wire compatibility contracts: `<PROTOCOL_CONTRACTS>`
- Board-only validation that AI cannot claim as passed: `<HARDWARE_TESTS>`

When relevant, review DMA buffer ownership, scheduler blocking, persistent-state
restore order, protected hardware resources, Flash layout, and wire compatibility
alongside the verified project constraints above.
