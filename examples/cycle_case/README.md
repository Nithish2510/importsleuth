# Intentional cycle example

The two modules in this example import each other on purpose. Use it to see the cycle report:

```console
importsleuth scan examples/cycle_case
```

The cycle is included as sample input for a static analyzer. This code is not part of the ImportSleuth package.
