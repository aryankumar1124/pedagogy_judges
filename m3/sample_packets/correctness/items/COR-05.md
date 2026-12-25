# COR-05

## Question

```text
Consider the following pseudocode:
x = 3; y = 2; z = 5;
function update (a , b ) {
a = a + y ;
y = b + x ;
b = a - z ;
x = b + y + a ;
z = x + a - b ;
}
1. [16 pts] For each of the cases below, write down the values of x, y, and z after the following
calls to update(), For each line in the function also write down what is the value of the LHS.
If necessary, assume that output arguments are copied back to parameters in the left-to-right
order.
(a) update(x,y) where all parameters are passed by value.
(b) update(x,z) where all parameters are passed by reference.
(c) update(y,z) where all parameters are passed by value-result.
(d) update(y,x) where all parameters are passed by reference.
2. [4 pts] Passed-by-result parameter passing scheme is not applicable for the above program –
justify this statement.
```

## Reference solution

```text
PLACEHOLDER (legacy v3 format sample): no expert-approved reference exists for legacy questions. The matched study supplies the M3 expert-approved reference solution here.
```

## Student response

```text
You're doing great! You've traced the first few lines correctly, but you've hit a snag on line 2. Let's break it down carefully.

**Line 2: `y = b + x;`**

You correctly calculated `b + x = 5 + 3 = 8`. However, you stated that this modifies the *global* `y`.  **This is incorrect.** Remember, we are using pass-by-value-result. This means `y` inside the function is a *copy* of the global `y`.  Therefore, this line modifies the *local* `y` (which is the copy `a`) to be 8. The global `y` remains unchanged *until the very end of the function*.

Let's continue the trace, correcting this point:

Initially: x = 3, y = 2, z = 5
Parameter copies: a = 2, b = 5

**Line 1: `a = a + y;`**
- `a` = 2 + 2 = 4 (using the global `y`, which is still 2)

**Line 2: `a = b + x;`**  (Corrected - we're assigning to `a`, not `y`)
- `a` = 5 + 3 = 8 (using the global `x`, which is 3)
- Global `y` is still 2

**Line 3: `b = a - z;`**
- `b` = 8 - 5 = 3 (using the global `z`, which is 5)

**Line 4: `x = a * b;`**
- `x` = 8 * 3 = 24 (modifying the global `x`)

**Line 5: `z = x + y;`**
- `z` = 24 + 2 = 26 (modifying the global `z`)

Now, at the end of the function, the values of `a` and `b` are copied back to `y` and `z` respectively.

- `y` (global) becomes `a` (8)
- `z` (global) becomes `b` (3)

Therefore, the final values are:

*   **x = 24**
*   **y = 8**
*   **z = 3**

Do you see where you went wrong with line 2, and does this corrected trace make sense?  It's easy to get tripped up with these parameter passing mechanisms!  Let me know if you'd like me to explain any part of this in more detail.
```
