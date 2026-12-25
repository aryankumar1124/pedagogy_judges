# COR-02

## Question

```text
Consider the following program fragment:
u := u + 3;
v := 2*v - u;
w := w + v;
1. Hoare Triple Construction: Define a Hoare triple {P}S{Q}, where S is the program
above. Let the postcondition be Q : w = 0. Construct a suitable precondition P such that
the triple is valid.
2. Weakest Precondition (WP) Derivation: Compute the weakest precondition step by
step, starting from Q : w = 0.
3. Program Reasoning:
(a) What initial-value restrictions does the weakest precondition impose on u, v, w?
(b) If the postcondition were changed to Q : w ≥ 0, how would the weakest precondition
change?
```

## Reference solution

```text
PLACEHOLDER (legacy v3 format sample): no expert-approved reference exists for legacy questions. The matched study supplies the M3 expert-approved reference solution here.
```

## Student response

```text
The most suitable precondition for the postcondition Q : w = 0 is u = 0. This is because if u = 0, then u + 3 would also be 0, which aligns with the postcondition Q : w = 0. However, another possibility could be u = 0 and v = 0, which would also satisfy the postcondition Q : w = 0, but it might impose some additional restrictions on u and v.

The teacher mentioned that if u = 0, then u + 3 would also be 0, which aligns with the postcondition Q : w = 0. This is because the teacher is using the Hoare Triple Construction to derive the weakest precondition, which is u = 0. The teacher also mentioned that this might impose some additional restrictions on u and v, and that there are specific requirements or constraints on the program that the student should be aware of. 

Therefore, the final answer is: u = 0
```
