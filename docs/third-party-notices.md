# Third-party dependency notices and inventory

This inventory records resolved metadata for the source-only release candidate; it does not apply a project license and does not grant rights to research sources or project assets. Python packages were resolved without installation from the pyproject.toml runtime and test extras on CPython 3.12.10/Windows x64 using pip dry-run reports on 2026-12-05; exact pins are in [requirements-py312-lock.txt](../requirements-py312-lock.txt). setuptools is the isolated build requirement. Re-resolve for other OS/architectures. Python license expressions come from package metadata except Colorama, whose upstream PyPI project page identifies BSD 3-Clause: https://pypi.org/project/colorama/.

The Node inventory uses frontend/package-lock.json and the candidate installed package metadata (371 installed package directories). The source archive excludes node_modules; consumers installing dependencies receive package license files from the package distributions. In any compiled/binary redistribution, retain upstream license/copyright and NOTICE materials and provide applicable attributions.

## Python resolved packages

| Package | Version | License expression | Scope |
|---|---:|---|---|
| annotated-doc | 0.0.7 | MIT | transitive (runtime/test) |
| annotated-types | 0.8.0 | MIT | transitive (runtime/test) |
| anyio | 4.16.0 | MIT | transitive (runtime/test) |
| argon2-cffi | 25.1.0 | MIT | runtime |
| argon2-cffi-bindings | 26.2.0 | MIT | transitive (runtime/test) |
| certifi | 2026.11.20 | MPL-2.0 | transitive (runtime/test) |
| cffi | 2.1.1 | MIT-0 | transitive (runtime/test) |
| click | 8.5.1 | BSD-3-Clause | transitive (runtime/test) |
| colorama | 0.4.6 | BSD-3-Clause (upstream PyPI metadata; resolved 0.4.6) | transitive (runtime/test) |
| et_xmlfile | 2.0.0 | MIT | transitive (runtime/test) |
| fastapi | 0.165.2 | MIT | runtime |
| h11 | 0.16.0 | MIT | transitive (runtime/test) |
| httpcore | 1.0.9 | BSD-3-Clause | transitive (runtime/test) |
| httpcore2 | 2.18.0 | BSD-3-Clause | transitive (runtime/test) |
| httpx | 0.29.0 | BSD-3-Clause | test |
| httpx2 | 2.18.0 | BSD-3-Clause | transitive (runtime/test) |
| idna | 3.21 | BSD-3-Clause | transitive (runtime/test) |
| iniconfig | 2.3.1 | MIT | transitive (runtime/test) |
| jiter | 0.19.0 | MIT | transitive (runtime/test) |
| openai | 3.65.0 | Apache-2.0 | runtime |
| openpyxl | 3.1.5 | MIT | runtime |
| opentelemetry-api | 1.46.1 | Apache-2.0 | transitive (runtime/test) |
| packaging | 26.4 | Apache-2.0 OR BSD-2-Clause | transitive (runtime/test) |
| pluggy | 1.7.0 | MIT | transitive (runtime/test) |
| pycparser | 3.12 | BSD-3-Clause | transitive (runtime/test) |
| pydantic | 2.14.4 | MIT | runtime |
| pydantic_core | 2.50.5 | MIT | transitive (runtime/test) |
| Pygments | 2.21.0 | BSD-2-Clause | transitive (runtime/test) |
| pypdf | 7.2.0 | BSD-3-Clause | runtime |
| pytest | 9.2.0 | MIT | test |
| python-multipart | 0.0.34 | Apache-2.0 | runtime |
| setuptools | 84.2.1 | MIT | build |
| sniffio | 1.3.1 | MIT OR Apache-2.0 | transitive (runtime/test) |
| SQLAlchemy | 2.1.10 | MIT | runtime |
| starlette | 1.10.0 | BSD-3-Clause | transitive (runtime/test) |
| truststore | 0.10.5 | MIT | transitive (runtime/test) |
| typing_extensions | 4.16.0 | PSF-2.0 | transitive (runtime/test) |
| typing-inspection | 0.4.5 | MIT | transitive (runtime/test) |
| uvicorn | 0.55.0 | BSD-3-Clause | runtime |

Permissive MIT/BSD/Apache-style notices must be retained when redistributing covered package code. Apache-2.0 requires its license and applicable NOTICE/attribution terms. certifi is MPL-2.0; preserve its notice and comply with MPL conditions if distributing or modifying covered files. This project does not bundle these Python dependencies in the source archive.

## Node resolved packages

| Package | Version | License expression | Scope | License text in installed package |
|---|---:|---|---|---|
| `@alloc/quick-lru` | 5.3.0 | MIT | development | available in installed package |
| `@babel/code-frame` | 7.29.17 | MIT | development | available in installed package |
| `@babel/compat-data` | 7.29.17 | MIT | development | available in installed package |
| `@babel/core` | 7.29.17 | MIT | development | available in installed package |
| `@babel/generator` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-compilation-targets` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-globals` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-module-imports` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-module-transforms` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-string-parser` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-validator-identifier` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helper-validator-option` | 7.29.17 | MIT | development | available in installed package |
| `@babel/helpers` | 7.29.17 | MIT | development | available in installed package |
| `@babel/parser` | 7.29.17 | MIT | development | available in installed package |
| `@babel/template` | 7.29.17 | MIT | development | available in installed package |
| `@babel/traverse` | 7.29.17 | MIT | development | available in installed package |
| `@babel/types` | 7.29.17 | MIT | development | available in installed package |
| `@emnapi/core` | 1.11.3 | MIT | development | available in installed package |
| `@emnapi/runtime` | 1.11.3 | MIT | development | available in installed package |
| `@emnapi/wasi-threads` | 1.2.3 | MIT | development | available in installed package |
| `@eslint-community/eslint-utils` | 4.10.1 | MIT | development | available in installed package |
| `@eslint-community/eslint-utils` | 4.9.1 | MIT | development | available in installed package |
| `@eslint-community/regexpp` | 4.12.4 | MIT | development | available in installed package |
| `@eslint/config-array` | 0.21.2 | Apache-2.0 | development | available in installed package |
| `@eslint/config-helpers` | 0.4.2 | Apache-2.0 | development | available in installed package |
| `@eslint/core` | 0.17.0 | Apache-2.0 | development | available in installed package |
| `@eslint/eslintrc` | 3.3.7 | MIT | development | available in installed package |
| `@eslint/js` | 9.39.5 | MIT | development | available in installed package |
| `@eslint/object-schema` | 2.1.7 | Apache-2.0 | development | available in installed package |
| `@eslint/plugin-kit` | 0.4.1 | Apache-2.0 | development | available in installed package |
| `@fontsource/ibm-plex-mono` | 5.3.0 | OFL-1.1 | production/optional | available in installed package |
| `@fontsource/inter` | 5.3.0 | OFL-1.1 | production/optional | available in installed package |
| `@fontsource/source-serif-4` | 5.3.1 | OFL-1.1 | production/optional | available in installed package |
| `@humanfs/core` | 0.19.2 | Apache-2.0 | development | available in installed package |
| `@humanfs/node` | 0.16.8 | Apache-2.0 | development | available in installed package |
| `@humanfs/types` | 0.15.0 | Apache-2.0 | development | no colocated license text |
| `@humanwhocodes/module-importer` | 1.0.1 | Apache-2.0 | development | available in installed package |
| `@humanwhocodes/retry` | 0.4.3 | Apache-2.0 | development | available in installed package |
| `@img/colour` | 1.1.0 | MIT | production/optional | available in installed package |
| `@img/sharp-win32-x64` | 0.35.6 | Apache-2.0 AND LGPL-3.0-or-later | production/optional | available in installed package |
| `@isaacs/nonrecursive-glob-match` | 1.1.0 | BlueOak-1.0.0 | development | available in installed package |
| `@jridgewell/gen-mapping` | 0.3.13 | MIT | development | available in installed package |
| `@jridgewell/remapping` | 2.3.5 | MIT | development | available in installed package |
| `@jridgewell/resolve-uri` | 3.1.3 | MIT | development | available in installed package |
| `@jridgewell/sourcemap-codec` | 1.6.0 | MIT | development | available in installed package |
| `@jridgewell/trace-mapping` | 0.3.31 | MIT | development | available in installed package |
| `@napi-rs/wasm-runtime` | 1.2.2 | MIT | development | no colocated license text |
| `@next/env` | 16.5.0 | MIT | production/optional | available in installed package |
| `@next/eslint-plugin-next` | 16.5.0 | MIT | development | available in installed package |
| `@next/safe-image-optimization` | 0.0.5 | MIT | production/optional | available in installed package |
| `@next/safe-image-optimization-win32-x64-msvc` | 0.0.5 | MIT | production/optional | available in installed package |
| `@next/swc-win32-x64-msvc` | 16.5.0 | MIT | production/optional | available in installed package |
| `@nodelib/fs.scandir` | 2.1.5 | MIT | development | available in installed package |
| `@nodelib/fs.stat` | 2.0.5 | MIT | development | available in installed package |
| `@nodelib/fs.walk` | 1.2.8 | MIT | development | available in installed package |
| `@nolyfill/is-core-module` | 1.0.39 | MIT | development | available in installed package |
| `@rtsao/scc` | 1.1.0 | MIT | development | available in installed package |
| `@swc/helpers` | 0.5.24 | Apache-2.0 | production/optional | available in installed package |
| `@tailwindcss/node` | 4.3.5 | MIT | development | available in installed package |
| `@tailwindcss/oxide` | 4.3.5 | MIT | development | available in installed package |
| `@tailwindcss/oxide-wasm32-wasi` | 4.3.5 | MIT | development | no colocated license text |
| `@tailwindcss/oxide-win32-x64-msvc` | 4.3.5 | MIT | development | available in installed package |
| `@tailwindcss/postcss` | 4.3.5 | MIT | development | available in installed package |
| `@tybys/wasm-util` | 0.10.3 | MIT | development | no colocated license text |
| `@types/estree` | 1.0.11 | MIT | development | available in installed package |
| `@types/json-schema` | 7.0.15 | MIT | development | available in installed package |
| `@types/json5` | 0.0.29 | MIT | development | no colocated license text |
| `@types/node` | 24.19.4 | MIT | development | available in installed package |
| `@types/react` | 19.3.3 | MIT | production/optional | available in installed package |
| `@types/react-dom` | 19.3.0 | MIT | development | available in installed package |
| `@typescript-eslint/eslint-plugin` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/parser` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/project-service` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/scope-manager` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/tsconfig-utils` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/type-utils` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/types` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/typescript-estree` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/utils` | 8.74.0 | MIT | development | available in installed package |
| `@typescript-eslint/visitor-keys` | 8.74.0 | MIT | development | available in installed package |
| `@unrs/resolver-binding-win32-x64-msvc` | 1.13.0 | MIT | development | no colocated license text |
| `acorn` | 8.19.0 | MIT | development | available in installed package |
| `acorn-jsx` | 5.3.2 | MIT | development | available in installed package |
| `ajv` | 6.15.0 | MIT | development | available in installed package |
| `ansi-styles` | 4.3.0 | MIT | development | available in installed package |
| `argparse` | 2.0.1 | Python-2.0 | development | available in installed package |
| `aria-query` | 5.3.2 | Apache-2.0 | development | available in installed package |
| `array-buffer-byte-length` | 1.0.2 | MIT | development | available in installed package |
| `array-includes` | 3.2.0 | MIT | development | available in installed package |
| `array.prototype.findlast` | 1.2.5 | MIT | development | available in installed package |
| `array.prototype.findlastindex` | 1.2.6 | MIT | development | available in installed package |
| `array.prototype.flat` | 1.3.3 | MIT | development | available in installed package |
| `array.prototype.flatmap` | 1.3.3 | MIT | development | available in installed package |
| `array.prototype.tosorted` | 1.1.4 | MIT | development | available in installed package |
| `arraybuffer.prototype.slice` | 1.0.4 | MIT | development | available in installed package |
| `ast-types-flow` | 0.0.8 | MIT | development | available in installed package |
| `async-function` | 1.0.0 | MIT | development | available in installed package |
| `available-typed-arrays` | 1.0.7 | MIT | development | available in installed package |
| `axe-core` | 4.14.1 | MPL-2.0 | development | available in installed package |
| `axobject-query` | 4.1.0 | Apache-2.0 | development | available in installed package |
| `balanced-match` | 4.0.4 | MIT | development | available in installed package |
| `balanced-match` | 1.0.2 | MIT | development | available in installed package |
| `baseline-browser-mapping` | 2.11.41 | Apache-2.0 | production/optional | available in installed package |
| `brace-expansion` | 5.1.2 | MIT | development | available in installed package |
| `brace-expansion` | 1.1.22 | MIT | development | available in installed package |
| `braces` | 3.0.3 | MIT | development | available in installed package |
| `browserslist` | 4.29.6 | MIT | development | available in installed package |
| `call-bind` | 1.0.9 | MIT | development | available in installed package |
| `call-bind-apply-helpers` | 1.0.2 | MIT | development | available in installed package |
| `call-bound` | 1.0.4 | MIT | development | available in installed package |
| `callsites` | 3.1.0 | MIT | development | available in installed package |
| `caniuse-lite` | 1.0.30001829 | CC-BY-4.0 | production/optional | available in installed package |
| `chalk` | 4.1.2 | MIT | development | available in installed package |
| `client-only` | 0.0.1 | MIT | production/optional | no colocated license text |
| `color-convert` | 2.0.1 | MIT | development | available in installed package |
| `color-name` | 1.1.4 | MIT | development | available in installed package |
| `concat-map` | 0.0.1 | MIT | development | available in installed package |
| `convert-source-map` | 2.0.0 | MIT | development | available in installed package |
| `cross-spawn` | 7.1.2 | MIT | development | available in installed package |
| `csstype` | 3.2.4 | MIT | production/optional | available in installed package |
| `damerau-levenshtein` | 1.0.8 | BSD-2-Clause | development | available in installed package |
| `data-view-buffer` | 1.0.2 | MIT | development | available in installed package |
| `data-view-byte-length` | 1.0.2 | MIT | development | available in installed package |
| `data-view-byte-offset` | 1.0.1 | MIT | development | available in installed package |
| `debug` | 4.4.3 | MIT | development | available in installed package |
| `debug` | 3.2.7 | MIT | development | available in installed package |
| `debug` | 3.2.7 | MIT | development | available in installed package |
| `debug` | 3.2.7 | MIT | development | available in installed package |
| `deep-is` | 0.1.4 | MIT | development | available in installed package |
| `define-data-property` | 1.1.4 | MIT | development | available in installed package |
| `define-properties` | 1.2.1 | MIT | development | available in installed package |
| `detect-libc` | 2.1.2 | Apache-2.0 | production/optional | available in installed package |
| `doctrine` | 2.1.0 | Apache-2.0 | development | available in installed package |
| `dunder-proto` | 1.0.1 | MIT | development | available in installed package |
| `electron-to-chromium` | 1.5.497 | ISC | development | available in installed package |
| `emoji-regex` | 9.2.2 | MIT | development | no colocated license text |
| `enhanced-resolve` | 5.27.1 | MIT | development | available in installed package |
| `es-abstract` | 1.24.2 | MIT | development | available in installed package |
| `es-abstract-get` | 1.0.0 | MIT | development | available in installed package |
| `es-define-property` | 1.0.1 | MIT | development | available in installed package |
| `es-errors` | 1.3.0 | MIT | development | available in installed package |
| `es-iterator-helpers` | 1.4.0 | MIT | development | available in installed package |
| `es-object-atoms` | 1.1.2 | MIT | development | available in installed package |
| `es-set-tostringtag` | 2.1.0 | MIT | development | available in installed package |
| `es-shim-unscopables` | 1.1.0 | MIT | development | available in installed package |
| `es-to-primitive` | 1.3.4 | MIT | development | available in installed package |
| `escalade` | 3.2.0 | MIT | development | available in installed package |
| `escape-string-regexp` | 4.0.0 | MIT | development | available in installed package |
| `eslint` | 9.39.5 | MIT | development | available in installed package |
| `eslint-config-next` | 16.5.0 | MIT | development | available in installed package |
| `eslint-import-resolver-node` | 0.3.10 | MIT | development | available in installed package |
| `eslint-import-resolver-typescript` | 3.10.1 | ISC | development | available in installed package |
| `eslint-module-utils` | 2.14.0 | MIT | development | available in installed package |
| `eslint-plugin-import` | 2.32.0 | MIT | development | available in installed package |
| `eslint-plugin-jsx-a11y` | 6.10.2 | MIT | development | available in installed package |
| `eslint-plugin-react` | 7.37.5 | MIT | development | available in installed package |
| `eslint-plugin-react-hooks` | 7.1.1 | MIT | development | available in installed package |
| `eslint-scope` | 8.4.0 | BSD-2-Clause | development | available in installed package |
| `eslint-visitor-keys` | 3.4.3 | Apache-2.0 | development | available in installed package |
| `eslint-visitor-keys` | 3.4.3 | Apache-2.0 | development | available in installed package |
| `eslint-visitor-keys` | 5.0.1 | Apache-2.0 | development | available in installed package |
| `eslint-visitor-keys` | 4.2.1 | Apache-2.0 | development | available in installed package |
| `espree` | 10.4.0 | BSD-2-Clause | development | available in installed package |
| `esquery` | 1.7.0 | BSD-3-Clause | development | available in installed package |
| `esrecurse` | 4.3.0 | BSD-2-Clause | development | no colocated license text |
| `estraverse` | 5.3.0 | BSD-2-Clause | development | no colocated license text |
| `esutils` | 2.0.3 | BSD-2-Clause | development | no colocated license text |
| `fast-deep-equal` | 3.1.3 | MIT | development | available in installed package |
| `fast-glob` | 3.3.1 | MIT | development | available in installed package |
| `fast-json-stable-stringify` | 2.1.0 | MIT | development | available in installed package |
| `fast-levenshtein` | 2.0.6 | MIT | development | available in installed package |
| `fastq` | 1.20.3 | ISC | development | available in installed package |
| `fdir` | 6.5.0 | MIT | development | available in installed package |
| `file-entry-cache` | 8.0.0 | MIT | development | available in installed package |
| `fill-range` | 7.1.1 | MIT | development | available in installed package |
| `find-up` | 5.0.0 | MIT | development | available in installed package |
| `flat-cache` | 4.0.1 | MIT | development | available in installed package |
| `flatted` | 3.5.1 | ISC | development | available in installed package |
| `for-each` | 0.3.5 | MIT | development | available in installed package |
| `function-bind` | 1.1.2 | MIT | development | available in installed package |
| `function.prototype.name` | 1.2.0 | MIT | development | available in installed package |
| `functions-have-names` | 1.2.3 | MIT | development | available in installed package |
| `generator-function` | 2.0.1 | MIT | development | available in installed package |
| `gensync` | 1.0.0-beta.2 | MIT | development | available in installed package |
| `get-intrinsic` | 1.3.0 | MIT | development | available in installed package |
| `get-proto` | 1.0.1 | MIT | development | available in installed package |
| `get-symbol-description` | 1.1.0 | MIT | development | available in installed package |
| `get-tsconfig` | 4.14.3 | MIT | development | available in installed package |
| `glob-parent` | 5.1.2 | ISC | development | available in installed package |
| `glob-parent` | 6.0.2 | ISC | development | available in installed package |
| `globals` | 16.4.0 | MIT | development | available in installed package |
| `globals` | 14.0.0 | MIT | development | available in installed package |
| `globalthis` | 1.0.4 | MIT | development | available in installed package |
| `gopd` | 1.2.0 | MIT | development | available in installed package |
| `graceful-fs` | 4.2.12 | BlueOak-1.0.0 | development | available in installed package |
| `has-bigints` | 1.1.0 | MIT | development | available in installed package |
| `has-flag` | 4.0.0 | MIT | development | available in installed package |
| `has-property-descriptors` | 1.0.2 | MIT | development | available in installed package |
| `has-proto` | 1.2.0 | MIT | development | available in installed package |
| `has-symbols` | 1.1.0 | MIT | development | available in installed package |
| `has-tostringtag` | 1.0.2 | MIT | development | available in installed package |
| `hasown` | 2.0.4 | MIT | development | available in installed package |
| `hermes-estree` | 0.25.1 | MIT | development | available in installed package |
| `hermes-parser` | 0.25.1 | MIT | development | available in installed package |
| `ignore` | 7.0.17 | MIT | development | no colocated license text |
| `ignore` | 5.3.2 | MIT | development | no colocated license text |
| `import-fresh` | 3.3.1 | MIT | development | available in installed package |
| `imurmurhash` | 0.1.4 | MIT | development | no colocated license text |
| `internal-slot` | 1.1.0 | MIT | development | available in installed package |
| `is-array-buffer` | 3.0.5 | MIT | development | available in installed package |
| `is-async-function` | 2.1.1 | MIT | development | available in installed package |
| `is-bigint` | 1.1.0 | MIT | development | available in installed package |
| `is-boolean-object` | 1.2.2 | MIT | development | available in installed package |
| `is-bun-module` | 2.0.0 | MIT | development | available in installed package |
| `is-callable` | 1.2.7 | MIT | development | available in installed package |
| `is-core-module` | 2.18.0 | MIT | development | available in installed package |
| `is-data-view` | 1.0.2 | MIT | development | available in installed package |
| `is-date-object` | 1.1.0 | MIT | development | available in installed package |
| `is-document.all` | 1.0.0 | MIT | development | available in installed package |
| `is-extglob` | 2.1.1 | MIT | development | available in installed package |
| `is-finalizationregistry` | 1.1.1 | MIT | development | available in installed package |
| `is-generator-function` | 1.1.2 | MIT | development | available in installed package |
| `is-glob` | 4.0.3 | MIT | development | available in installed package |
| `is-map` | 2.0.3 | MIT | development | available in installed package |
| `is-negative-zero` | 2.0.3 | MIT | development | available in installed package |
| `is-number` | 7.0.0 | MIT | development | available in installed package |
| `is-number-object` | 1.1.1 | MIT | development | available in installed package |
| `is-regex` | 1.2.1 | MIT | development | available in installed package |
| `is-set` | 2.0.3 | MIT | development | available in installed package |
| `is-shared-array-buffer` | 1.0.4 | MIT | development | available in installed package |
| `is-string` | 1.1.1 | MIT | development | available in installed package |
| `is-symbol` | 1.1.1 | MIT | development | available in installed package |
| `is-typed-array` | 1.1.15 | MIT | development | available in installed package |
| `is-weakmap` | 2.0.2 | MIT | development | available in installed package |
| `is-weakref` | 1.1.1 | MIT | development | available in installed package |
| `is-weakset` | 2.0.4 | MIT | development | available in installed package |
| `isarray` | 2.0.5 | MIT | development | available in installed package |
| `isexe` | 2.0.0 | ISC | development | available in installed package |
| `iterator.prototype` | 1.1.5 | MIT | development | available in installed package |
| `jiti` | 2.7.0 | MIT | development | available in installed package |
| `js-tokens` | 4.0.0 | MIT | development | available in installed package |
| `js-yaml` | 4.3.2 | MIT | development | available in installed package |
| `jsesc` | 3.1.0 | MIT | development | no colocated license text |
| `json-buffer` | 3.0.1 | MIT | development | available in installed package |
| `json-schema-traverse` | 0.4.1 | MIT | development | available in installed package |
| `json-stable-stringify-without-jsonify` | 1.0.1 | MIT | development | available in installed package |
| `json5` | 2.2.3 | MIT | development | available in installed package |
| `json5` | 1.0.2 | MIT | development | available in installed package |
| `jsx-ast-utils` | 3.3.5 | MIT | development | available in installed package |
| `keyv` | 4.5.4 | MIT | development | no colocated license text |
| `language-subtag-registry` | 0.3.23 | CC0-1.0 | development | no colocated license text |
| `language-tags` | 1.0.9 | MIT | development | no colocated license text |
| `levn` | 0.4.1 | MIT | development | available in installed package |
| `lightningcss` | 1.33.0 | MPL-2.0 | development | available in installed package |
| `lightningcss-win32-x64-msvc` | 1.33.0 | MPL-2.0 | development | available in installed package |
| `locate-path` | 6.0.0 | MIT | development | available in installed package |
| `lodash.merge` | 4.6.2 | MIT | development | available in installed package |
| `loose-envify` | 1.4.0 | MIT | development | available in installed package |
| `lru-cache` | 5.1.1 | ISC | development | available in installed package |
| `lucide-react` | 1.86.0 | ISC | production/optional | available in installed package |
| `magic-string` | 1.4.5 | MIT | development | available in installed package |
| `math-intrinsics` | 1.1.0 | MIT | development | available in installed package |
| `merge2` | 1.4.1 | MIT | development | available in installed package |
| `micromatch` | 4.0.8 | MIT | development | available in installed package |
| `minimatch` | 11.0.10 | BlueOak-1.0.0 | development | available in installed package |
| `minimatch` | 3.1.5 | ISC | development | available in installed package |
| `minimist` | 1.2.8 | MIT | development | available in installed package |
| `ms` | 2.1.3 | MIT | development | available in installed package |
| `nanoid` | 3.3.20 | MIT | production/optional | available in installed package |
| `napi-postinstall` | 0.3.8 | MIT | development | available in installed package |
| `natural-compare` | 1.4.0 | MIT | development | no colocated license text |
| `next` | 16.5.0 | MIT | production/optional | available in installed package |
| `node-exports-info` | 1.6.2 | MIT | development | available in installed package |
| `node-releases` | 2.0.67 | MIT | development | available in installed package |
| `object-assign` | 4.1.1 | MIT | development | available in installed package |
| `object-inspect` | 1.14.0 | MIT | development | available in installed package |
| `object-keys` | 1.1.1 | MIT | development | available in installed package |
| `object.assign` | 4.1.7 | MIT | development | available in installed package |
| `object.entries` | 1.1.9 | MIT | development | available in installed package |
| `object.fromentries` | 2.0.8 | MIT | development | available in installed package |
| `object.groupby` | 1.0.3 | MIT | development | available in installed package |
| `object.values` | 1.2.1 | MIT | development | available in installed package |
| `optionator` | 0.9.4 | MIT | development | available in installed package |
| `own-keys` | 1.0.2 | MIT | development | available in installed package |
| `p-limit` | 3.1.0 | MIT | development | available in installed package |
| `p-locate` | 5.0.0 | MIT | development | available in installed package |
| `parent-module` | 1.0.1 | MIT | development | available in installed package |
| `path-exists` | 4.0.0 | MIT | development | available in installed package |
| `path-key` | 3.1.1 | MIT | development | available in installed package |
| `path-parse` | 1.0.7 | MIT | development | available in installed package |
| `picocolors` | 1.1.1 | ISC | production/optional | available in installed package |
| `picomatch` | 2.3.2 | MIT | development | available in installed package |
| `picomatch` | 4.0.7 | MIT | development | available in installed package |
| `possible-typed-array-names` | 1.1.0 | MIT | development | available in installed package |
| `postcss` | 8.5.23 | MIT | production/optional | available in installed package |
| `postcss` | 8.5.34 | MIT | development | available in installed package |
| `prelude-ls` | 1.2.1 | MIT | development | available in installed package |
| `prop-types` | 15.8.1 | MIT | development | available in installed package |
| `punycode` | 2.3.1 | MIT | development | no colocated license text |
| `queue-microtask` | 1.2.3 | MIT | development | available in installed package |
| `react` | 19.3.1 | MIT | production/optional | available in installed package |
| `react-dom` | 19.3.1 | MIT | production/optional | available in installed package |
| `react-is` | 16.13.1 | MIT | development | available in installed package |
| `reflect.getprototypeof` | 1.0.10 | MIT | development | available in installed package |
| `regexp.prototype.flags` | 1.5.4 | MIT | development | available in installed package |
| `resolve` | 2.0.0-next.7 | MIT | development | available in installed package |
| `resolve-from` | 4.0.0 | MIT | development | available in installed package |
| `resolve-pkg-maps` | 1.0.0 | MIT | development | available in installed package |
| `reusify` | 1.1.0 | MIT | development | available in installed package |
| `run-parallel` | 1.2.0 | MIT | development | available in installed package |
| `safe-array-concat` | 1.1.4 | MIT | development | available in installed package |
| `safe-push-apply` | 1.0.0 | MIT | development | available in installed package |
| `safe-regex-test` | 1.1.0 | MIT | development | available in installed package |
| `scheduler` | 0.28.0 | MIT | production/optional | available in installed package |
| `semver` | 7.8.6 | ISC | development | available in installed package |
| `semver` | 7.8.6 | ISC | development | available in installed package |
| `semver` | 6.3.2 | ISC | development | available in installed package |
| `semver` | 7.8.6 | ISC | production/optional | available in installed package |
| `set-function-length` | 1.2.2 | MIT | development | available in installed package |
| `set-function-name` | 2.0.2 | MIT | development | available in installed package |
| `set-proto` | 1.0.0 | MIT | development | available in installed package |
| `sharp` | 0.35.6 | Apache-2.0 | production/optional | available in installed package |
| `shebang-command` | 2.0.0 | MIT | development | available in installed package |
| `shebang-regex` | 3.0.0 | MIT | development | available in installed package |
| `side-channel` | 1.1.1 | MIT | development | available in installed package |
| `side-channel-list` | 1.0.1 | MIT | development | available in installed package |
| `side-channel-map` | 1.0.1 | MIT | development | available in installed package |
| `side-channel-weakmap` | 1.0.2 | MIT | development | available in installed package |
| `source-map-js` | 1.3.0 | BSD-3-Clause | production/optional | available in installed package |
| `stable-hash` | 0.0.5 | MIT | development | no colocated license text |
| `stop-iteration-iterator` | 1.1.0 | MIT | development | available in installed package |
| `string.prototype.includes` | 2.0.1 | MIT | development | available in installed package |
| `string.prototype.matchall` | 4.1.0 | MIT | development | available in installed package |
| `string.prototype.repeat` | 1.0.0 | MIT | development | no colocated license text |
| `string.prototype.trim` | 1.2.11 | MIT | development | available in installed package |
| `string.prototype.trimend` | 1.0.10 | MIT | development | available in installed package |
| `string.prototype.trimstart` | 1.0.8 | MIT | development | available in installed package |
| `strip-bom` | 3.0.0 | MIT | development | available in installed package |
| `strip-json-comments` | 3.1.1 | MIT | development | available in installed package |
| `styled-jsx` | 5.1.6 | MIT | production/optional | available in installed package |
| `supports-color` | 7.2.0 | MIT | development | available in installed package |
| `supports-preserve-symlinks-flag` | 1.0.0 | MIT | development | available in installed package |
| `tailwindcss` | 4.3.5 | MIT | development | available in installed package |
| `tapable` | 2.3.4 | MIT | development | available in installed package |
| `tinyglobby` | 0.2.17 | MIT | development | available in installed package |
| `to-regex-range` | 5.0.1 | MIT | development | available in installed package |
| `ts-api-utils` | 2.5.0 | MIT | development | available in installed package |
| `tsconfig-paths` | 3.15.0 | MIT | development | available in installed package |
| `tslib` | 2.8.1 | 0BSD | development | available in installed package |
| `type-check` | 0.4.0 | MIT | development | available in installed package |
| `typed-array-buffer` | 1.0.3 | MIT | development | available in installed package |
| `typed-array-byte-length` | 1.0.3 | MIT | development | available in installed package |
| `typed-array-byte-offset` | 1.0.5 | MIT | development | available in installed package |
| `typed-array-length` | 1.0.8 | MIT | development | available in installed package |
| `typescript` | 6.0.3 | Apache-2.0 | development | available in installed package |
| `typescript-eslint` | 8.74.0 | MIT | development | available in installed package |
| `unbox-primitive` | 1.1.0 | MIT | development | available in installed package |
| `undici-types` | 7.24.6 | MIT | development | available in installed package |
| `unrs-resolver` | 1.13.0 | MIT | development | available in installed package |
| `update-browserslist-db` | 1.4.0 | MIT | development | available in installed package |
| `uri-js` | 4.4.1 | BSD-2-Clause | development | available in installed package |
| `which` | 2.0.2 | ISC | development | available in installed package |
| `which-boxed-primitive` | 1.1.1 | MIT | development | available in installed package |
| `which-builtin-type` | 1.2.1 | MIT | development | available in installed package |
| `which-collection` | 1.0.2 | MIT | development | available in installed package |
| `which-typed-array` | 1.1.24 | MIT | development | available in installed package |
| `word-wrap` | 1.2.5 | MIT | development | available in installed package |
| `yallist` | 3.1.1 | ISC | development | available in installed package |
| `yocto-queue` | 0.1.0 | MIT | development | available in installed package |
| `zod` | 4.6.7 | MIT | development | available in installed package |
| `zod-validation-error` | 4.0.2 | MIT | development | available in installed package |

### Special notice and review items

- The three @fontsource/* packages declare OFL-1.1; matching notices are tracked under frontend/public/font-licenses/ and must remain with the font assets.
- @img/sharp-win32-x64 declares Apache-2.0 AND LGPL-3.0-or-later and is production/optional. Verify the target platform/package output and carry the corresponding Apache/LGPL notices and applicable LGPL materials if included in any compiled release.
- caniuse-lite declares CC-BY-4.0 and is production/optional; include attribution if its covered data is redistributed in a build.
- axe-core and both installed lightningcss packages declare MPL-2.0 but are development dependencies; retain notices if redistributed.
- BlueOak-1.0.0, Python-2.0, and other expressions are listed exactly in the inventory; preserve their respective notices on redistribution.
- 22 installed package directories have a license expression but no colocated license text: `@humanfs/types@0.15.0`, `@napi-rs/wasm-runtime@1.2.2`, `@tailwindcss/oxide-wasm32-wasi@4.3.5`, `@tybys/wasm-util@0.10.3`, `@types/json5@0.0.29`, `@unrs/resolver-binding-win32-x64-msvc@1.13.0`, `client-only@0.0.1`, `emoji-regex@9.2.2`, `esrecurse@4.3.0`, `estraverse@5.3.0`, `esutils@2.0.3`, `ignore@7.0.17`, `ignore@5.3.2`, `imurmurhash@0.1.4`, `jsesc@3.1.0`, `keyv@4.5.4`, `language-subtag-registry@0.3.23`, `language-tags@1.0.9`, `natural-compare@1.4.0`, `punycode@2.3.1`, `stable-hash@0.0.5`, `string.prototype.repeat@1.0.0`. Their package metadata is present; verify or obtain upstream notice text before bundling those package files.
- No project root LICENSE file is added. Public repository visibility does not select an open-source license.
