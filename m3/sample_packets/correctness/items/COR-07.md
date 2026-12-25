# COR-07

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
Okay, let me try these out.

1.  **int to string(add(10, 5))**  

    I think this is typeable. `add(10, 5)` results in an `int`, and `int to string()` converts that to a `string`. So the final type would be `string`.

2. **add("hello", "world")** 

    This one isn't typeable. `add()` only works with integers.

3. **greater than(10, 5)**

    This is typeable. `greater than()` works with integers and floats, and it returns a `boolean`.

4. **and(greater than(20, 10.5), equals("hi", "hi"))**

    I think this is typeable. `greater than()` returns a `boolean`, `equals()` returns a `boolean`, and `and()` takes two booleans and returns a boolean. 



Let me know if I got any of those wrong!
```
