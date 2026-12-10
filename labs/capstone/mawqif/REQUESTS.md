# Mawqif: three requests to choose from

From the product owner. Mawqif gives the visitors of a venue a parking permit
for the hours of their booking. It is one module, `mawqif.py`, with its tests.

    uv run pytest

## 1. A fine for staying too long

Some cars stay for hours after the event. The venue managers want a fine for that. It should
be reasonable, and people who are only a little late should not be punished.

## 2. More than one car for a large event

A wedding brings fifty cars and we issue one permit per booking. Let the organiser get
permits for the guests. We cannot hand out more permits than the car park has places, and I
do not want permits to be passed around.

## 3. Weekend prices

Parking is full on Friday and Saturday evenings. Finance asks whether the fee can be higher
then. It must stay simple enough to print on the sign at the gate.
