# COR-03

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
Okay, this looks tricky! Let me try to work through this pseudocode and figure out the values of x, y, and z for each of the different parameter passing methods. I'm going to start with part (a), where everything is passed by value. I'll try to keep track of everything as I go. 

So, initially we have x = 3, y = 2, and z = 5.

For (a) `update(x, y)` with value parameters:

*   Inside `update`, `a` gets the value of x (3) and `b` gets the value of y (2).
*   `a = a + y;`  `a` becomes 3 + 2 = 5.
*   `y = b + x;`  `y` becomes 2 + 3 = 5.  (This is the *original* y, not the `b` inside the function!)
*   `b = a - z;`  `b` becomes 5 - 5 = 0.
*   `x = b + y + a;` `x` becomes 0 + 5 + 5 = 10. (Again, the original x!)
*   `z = x + a - b;` `z` becomes 10 + 5 - 0 = 15. (The original z!)

So, after `update(x, y)` with value parameters, x = 10, y = 5, and z = 15. 

Let me know if that's right, and I'll move on to part (b). I think reference parameters will be different because the changes inside the function will affect the original variables.
```
