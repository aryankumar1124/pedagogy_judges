# COR-04

## Question

```text
Considering the operator definitions, where name(input type,...) → output type:
• add(int, int) → int (addition)
• concat(string, string) → string (concatenation)
• greater than(int, float) → boolean
• and(boolean, boolean) → boolean (logical AND)
• int to string(int) → string (type conversion)
• equals(string, string) → boolean
Using only the given operators, decide whether the following expressions ((a) to (d)) are typeable or not. If the expression is typeable, give its final type and expected output. Otherwise,
give a brief explanation of why it is not typeable.
1. int to string(add(10, 5))
2. add("hello", "world")
3. greater than(10, 5)
4. and(greater than(20, 10.5), equals("hi", "hi"))
```

## Reference solution

```text
PLACEHOLDER (legacy v3 format sample): no expert-approved reference exists for legacy questions. The matched study supplies the M3 expert-approved reference solution here.
```

## Student response

```text
Okay, I think I've got it!  

* **Expression (1):** `int_to_string(add(10, 5))` 
    * **Typeable:** Final type: `string`. Expected output: `\"15\"`
* **Expression (2):** `add(\"hello\", \"world\")`
    * **Not typeable**. The `add` operator only works with integers.
* **Expression (3):** `greater than(10, 5)`
    * **Not typeable**. The `greater than` operator expects `(int, float)`, but the expression provides `(int, int)`.
* **Expression (4):** `and(greater than(20, 10.5), equals(\"hi\", \"hi\"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True` 

Let me know if you need me to explain any of these in more detail.
```
