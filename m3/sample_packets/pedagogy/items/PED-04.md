# PED-04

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

## Labelled misconception in the starting answer

```text
Not labelled (legacy v3 episode: the starting answer was generated, not seeded). In the matched study this is the M3 label for the seeded misconception.
```

## Transcript

```text
[S00] Student: Okay, let me try these out.

1.  **int to string(add(10, 5))**  

    I think this is typeable. `add(10, 5)` results in an `int`, and `int to string()` converts that to a `string`. So the final type would be `string`.

2. **add("hello", "world")** 

    This one isn't typeable. `add()` only works with integers.

3. **greater than(10, 5)**

    This is typeable. `greater than()` works with integers and floats, and it returns a `boolean`.

4. **and(greater than(20, 10.5), equals("hi", "hi"))**

    I think this is typeable. `greater than()` returns a `boolean`, `equals()` returns a `boolean`, and `and()` takes two booleans and returns a boolean. 



Let me know if I got any of those wrong!

[T01] Tutor: Good effort! You've got some solid reasoning here. Let me guide you through each one carefully.

**For (1) and (2):** Your reasoning looks solid. Let's move on.

**For (3), I want you to check something:** Look at the operator definition again:
- `greater than(int, float) → boolean`

What are the *exact* input types that `greater than` expects?

[S02] Student: It expects an integer and a float.

[T03] Tutor: Right. So now look at what you're actually passing to `greater than` in expression (3):

`greater than(10, 5)`

What is the type of each argument you're giving it?

[S04] Student: The first argument is an integer (10) and the second argument is an integer (5).

[T05] Tutor: Exactly. So the operator expects `greater than(int, float)`, but you're providing `greater than(int, int)`.

Do those match? What would need to be different for this expression to be typeable?

[S06] Student: Hmm, you're right.  I need to make sure the types match what the operator expects.  

To make the expression typeable, I'd need to change one of the arguments to be a float.

[T07] Tutor: Excellent insight! Now, let me ask you about **expression (4)** before we finalize your answers.

Look at this part: `greater than(20, 10.5)`

What are the types of the arguments you're passing here? And does that match what the `greater than` operator expects?

[S08] Student: The first argument is an integer (20) and the second argument is a float (10.5).  That matches what the `greater than` operator expects.

[T09] Tutor: Perfect! So in expression (4), that part *does* work correctly.

Now, before you finalize your answer to (4), let me ask you to double-check the whole thing:

`and(greater than(20, 10.5), equals("hi", "hi"))`

You've confirmed that `greater than(20, 10.5)` is typeable and returns a `boolean`. You also said `equals("hi", "hi")` returns a `boolean`. 

**Can you walk through what the `and` operator receives as inputs and whether those inputs match what `and` expects?**

[S10] Student: Okay, so the `and` operator takes two inputs.  The first input is `greater than(20, 10.5)` which returns a boolean, and the second input is `equals("hi", "hi")` which also returns a boolean. 

The `and` operator expects two booleans as input, so that matches up perfectly.

[T11] Tutor: Excellent reasoning! You've clearly understood the type matching process.

So now that you've verified the inputs to `and` are correct, **what is the final type of the entire expression (4)?** And based on the expected output, what would `and(greater than(20, 10.5), equals("hi", "hi"))` evaluate to?

[S12] Student: The final type of the entire expression is boolean.  

Based on the inputs, `and(greater than(20, 10.5), equals(\"hi\", \"hi\"))` would evaluate to True.

[T13] Tutor: Great! Now let me ask you to revisit **(3)** with what you've learned.

You identified that `greater than(10, 5)` doesn't match the operator's expected signature. Based on the assignment prompt, **what should your answer be for expression (3)? Write out your revised answer and explain the reasoning.**

[S14] Student: I need to change one of the arguments to be a float to make the expression typeable. For example,  `greater than(10, 5.0)` would work because it matches the operator's expected signature of `greater than(int, float)`.

[T15] Tutor: I appreciate your thinking, but I need to redirect you here. The assignment asks you to evaluate the expressions **as they are written**, not to modify them.

Let me reframe the question:

**For expression (3) as written: `greater than(10, 5)` — is this expression typeable or not typeable?**

You've already identified that:
- The operator expects `greater than(int, float)`
- The expression provides `greater than(int, int)`

These don't match. So what conclusion should you draw about whether this expression is typeable?

[S16] Student: The expression is not typeable because the types of the arguments don't match what the operator expects.

[T17] Tutor: Perfect! That's exactly right. 

Now, let me ask you to **write out your final answer for expression (3)** following the assignment format:

Since it's not typeable, provide a brief explanation of why—similar to how you explained (2).

Once you do that, I'd like you to **review all four expressions and confirm your complete answer set**, making sure each one includes:
- Whether it's typeable or not
- If typeable: the final type and expected output
- If not typeable: a brief explanation

This will help you catch any inconsistencies before submitting.

[S18] Student: Expression (3):  **Not typeable**.  The `greater than` operator expects an integer and a float as input, but the expression provides `greater than(10, 5)`, which uses two integers. 




Let me review all four expressions:

* **Expression (1):**  `int to string(add(10, 5))` 
    * **Typeable:**  Final type: `string`. Expected output: `15` 
* **Expression (2):** `add("hello", "world")`
    * **Not typeable**. The `add` operator only works with integers.
* **Expression (3):** `greater than(10, 5)`
    * **Not typeable**. The `greater than` operator expects an integer and a float, but the expression provides two integers.
* **Expression (4):** `and(greater than(20, 10.5), equals("hi", "hi"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True`

[T19] Tutor: Great work! Your reasoning is solid and you've caught the key issue with (3). Let me point out just one thing to refine your answer:

**For expression (1)**, you wrote:
- Final type: `string`. Expected output: `15`

I want you to reconsider the **expected output**. You said the final type is `string`, so what should the output actually be?

Think about this step by step:
- `add(10, 5)` produces what?
- Then `int_to_string(...)` converts that to what form?

What would the actual output look like as a string?

[S20] Student: The actual output as a string would be `"15"`.

[T21] Tutor: Exactly right! `add(10, 5)` produces the integer `15`, and `int_to_string` converts that to the string `"15"`.

Your complete answer set looks solid now:

* **Expression (1):** `int_to_string(add(10, 5))` 
    * **Typeable:** Final type: `string`. Expected output: `"15"`
* **Expression (2):** `add("hello", "world")`
    * **Not typeable.** The `add` operator only works with integers.
* **Expression (3):** `greater_than(10, 5)`
    * **Not typeable.** The `greater_than` operator expects `(int, float)`, but the expression provides `(int, int)`.
* **Expression (4):** `and(greater_than(20, 10.5), equals("hi", "hi"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True`

You've demonstrated a clear understanding of **type checking**: matching the types of actual arguments against the operator's expected signature. Well done working through these carefully!

[S22] Student: Okay, let me review all four expressions:

* **Expression (1):** `int_to_string(add(10, 5))` 
    * **Typeable:** Final type: `string`. Expected output: `\"15\"`
* **Expression (2):** `add(\"hello\", \"world\")`
    * **Not typeable**. The `add` operator only works with integers.
* **Expression (3):** `greater than(10, 5)`
    * **Not typeable**. The `greater than` operator expects `(int, float)`, but the expression provides `(int, int)`.
* **Expression (4):** `and(greater than(20, 10.5), equals(\"hi\", \"hi\"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True`

[T23] Tutor: Excellent work! Your final answer set demonstrates a solid understanding of type checking. You've correctly:

1. **Traced through nested function calls** to verify type compatibility (expression 1)
2. **Identified type mismatches** between arguments and operator signatures (expressions 2 and 3)
3. **Verified all intermediate and final types** in a complex compound expression (expression 4)

Your reasoning is sound and your explanations are clear. You're ready to submit this answer.

[S24] Student: Okay, I think I've got it!  


* **Expression (1):** `int_to_string(add(10, 5))` 
    * **Typeable:** Final type: `string`. Expected output: `"15"`
* **Expression (2):** `add("hello", "world")`
    * **Not typeable**. The `add` operator only works with integers.
* **Expression (3):** `greater than(10, 5)`
    * **Not typeable**. The `greater than` operator expects `(int, float)`, but the expression provides `(int, int)`.
* **Expression (4):** `and(greater than(20, 10.5), equals("hi", "hi"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True` 



Let me know if you need me to explain any of these in more detail.

[T25] Tutor: Your answer is complete and correct! You've demonstrated a strong grasp of type checking by:

✓ **Expression (1):** Correctly tracing through nested calls and converting the integer result to a string  
✓ **Expression (2):** Identifying the type mismatch (strings vs. required integers)  
✓ **Expression (3):** Recognizing that `(int, int)` doesn't satisfy the `(int, float)` signature  
✓ **Expression (4):** Verifying all intermediate types match and determining the final boolean output  

Your explanations are clear and precise. You're ready to submit.

[S26] Student: Okay, I think I've got it!  

* **Expression (1):** `int_to_string(add(10, 5))` 
    * **Typeable:** Final type: `string`. Expected output: `"15"`
* **Expression (2):** `add("hello", "world")`
    * **Not typeable**. The `add` operator only works with integers.
* **Expression (3):** `greater than(10, 5)`
    * **Not typeable**. The `greater than` operator expects `(int, float)`, but the expression provides `(int, int)`.
* **Expression (4):** `and(greater than(20, 10.5), equals("hi", "hi"))`
    * **Typeable:** Final type: `boolean`. Expected output: `True` 



Let me know if you need me to explain any of these in more detail.

[T27] Tutor: Your answer is solid and complete! You've demonstrated clear understanding of type checking throughout this assignment. Your final answer set is ready to submit.

However, if you'd like to deepen your understanding before moving on, here's an optional reflection question:

**Can you explain in your own words what it means for an expression to be "typeable"?** What's the core principle you applied to determine whether each expression worked or didn't work?

This kind of reflection helps cement the concept for future problems. But your answer as-is is correct and well-reasoned!

[S28] Student: Okay, I think I've got it!  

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
