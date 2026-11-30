# The release build is shrunk and optimized by R8. These keep what is reached by name at run time.

# The narrator voice's native library calls back into these classes by name.
-keep class com.k2fsa.sherpa.onnx.** { *; }

# Enums are read back from saves by name.
-keepclassmembers enum * { *; }
