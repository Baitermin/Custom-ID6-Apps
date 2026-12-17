# Official BAITERMIN artwork

The [original PNG](baitermin-logo-original.png) is the owner's unchanged ZIP member. Its SHA-256 is `1bbf3901268a64bfe1ab67997992285ef2f6e5815ccd965629277748c2ccc0e3`.

The [master mask](../source/web/branding/wordmark.png) is a white RGBA texture with the same 2172 × 724 canvas. [The asset compiler](../source/tools/baitermin_brand.py) measures white coverage against black, removes low-contrast speckling and keeps the counters transparent. There is no font substitution, vector tracing, stretching or new lettering. The mask lives under web/branding for Go embedding. Preserve the reference and the existing third-party notices.

The app header uses a 108 × 36 tint of this master. Windows uses a 126 × 42 CSS mask and a square letterboxed icon set. Shell icons are fixed bronze. At 16 × 16 the full name is too small to read reliably. Use the window title and larger UI mark for identification. The upstream winres/logo.svg is retained for reference and is not the V2 mask.
