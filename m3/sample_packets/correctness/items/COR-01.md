# COR-01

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
After update(x, y) with pass-by-value, x is 10, y is 5, and z is 15. 

Looking back at the function, the global variables `y`, `x`, and `z` were modified. This is because the function directly accesses and modifies these global variables within its body.
```
