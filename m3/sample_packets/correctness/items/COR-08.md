# COR-08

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
I'm not sure where to start with the program fragment given in the question. The first step I'd like to take is to define the precondition P such that the postcondition Q : w = 0 is satisfied. 

One possible precondition P could be u = 0. This is because if u is 0, then u + 3 would also be 0, which aligns with the postcondition Q : w = 0. 

However, I'm not sure if this is the most suitable precondition. Another possibility could be u = 0 and v = 0. This would also satisfy the postcondition Q : w = 0, but it might impose some additional restrictions on u and v. 

Before I can proceed with the next steps, I'd like to know if there are any specific requirements or constraints on the program that I should be aware of.
```
