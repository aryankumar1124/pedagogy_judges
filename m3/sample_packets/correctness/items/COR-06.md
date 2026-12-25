# COR-06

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
Okay, I'll try to solve this. 

Let me think about how parameter passing works and how it affects the values of x, y, and z in each case.  


I'll start with part (a) since it seems the simplest.
```
