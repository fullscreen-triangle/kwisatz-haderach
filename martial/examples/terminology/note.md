# Reserving the reader

The queue gives each run a slot on the plate reader. A *slot* is one reserved interval on one device.

When a run ends early, its holder gives the slot back, and the next job may start inside the same window.

A *scheduler* is a program that assigns jobs to devices over time. Ours is not a look-ahead scheduler: it reserves and waits.

The queue writes each result to the Laboratory Information Management System (LIMS) and exports the day as RDF.

A *profile* is the list of slots one run asks for.

A new release of the firmware changes none of these rules.
