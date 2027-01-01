/* Static syntax only. Never load, transpile or evaluate module configuration. */
'use strict';
const fs = require('node:fs');
const ts = require('typescript');

if (ts.version !== '6.0.3') throw new Error('unsupported TypeScript parser version');
const input = JSON.parse(fs.readFileSync(0, 'utf8'));
const kind = /\.tsx$/.test(input.path) ? ts.ScriptKind.TSX : /\.jsx$/.test(input.path) ? ts.ScriptKind.JSX
  : /\.[cm]?ts$/.test(input.path) ? ts.ScriptKind.TS : ts.ScriptKind.JS;
const file = ts.createSourceFile(input.path, input.text, ts.ScriptTarget.Latest, true, kind);
const result = { imports: [], literals: [], commands: [], errors: [] };
const aliases = new Map();
const safeAliases = new Map();
const customRequires = new Map();
const dirVars = new Map();
const fileReadVars = new Map();
const dataUrlParams = new Map();
const gitHelpers = new Map();
const approvedCalls = new Set();
const processModules = new Set(['child_process', 'node:child_process', 'worker_threads', 'node:worker_threads', 'module', 'node:module', 'vm', 'node:vm', 'process', 'node:process']);
const safeUtilityModules = new Set(['url', 'node:url', 'path', 'node:path', 'fs/promises', 'node:fs/promises']);
const syntaxModules = new Set([...processModules, '@playwright/test']);
const line = node => file.getLineAndCharacterOfPosition(node.getStart(file)).line + 1;
const text = node => node && ts.isStringLiteralLike(node) ? node.text : null;
const error = (node, message) => result.errors.push([line(node), message]);
const reflectiveProcess = target => /^process\.(?:chdir|dlopen|getBuiltinModule|binding|_linkedBinding|execve|loadEnvFile|mainModule)(?:\.|$)/.test(target);
const safeName = node => !node ? '' : ts.isIdentifier(node) ? (safeAliases.get(node.text) || '')
  : ts.isPropertyAccessExpression(node) ? (safeName(node.expression) ? safeName(node.expression) + '.' + node.name.text : '') : '';
const isImportMetaUrl = node => Boolean(node && ts.isPropertyAccessExpression(node) && node.name.text === 'url'
  && ts.isMetaProperty(node.expression) && node.expression.keywordToken === ts.SyntaxKind.ImportKeyword
  && node.expression.name.text === 'meta');
const newRelativeImportMetaUrl = node => {
  if (!node || !ts.isNewExpression(node) || !ts.isIdentifier(node.expression) || node.expression.text !== 'URL') return null;
  const args = node.arguments || [];
  if (args.length !== 2 || !isImportMetaUrl(args[1])) return null;
  const rel = text(args[0]);
  return rel !== null && rel.startsWith('.') ? rel : null;
};
const fileUrlToPathRelative = node => {
  if (!node || !ts.isCallExpression(node) || safeName(node.expression) !== 'url.fileURLToPath' || node.arguments.length !== 1) return null;
  return newRelativeImportMetaUrl(node.arguments[0]);
};
const isImportMetaDirname = node => Boolean(node && ts.isCallExpression(node)
  && safeName(node.expression) === 'path.dirname' && node.arguments.length === 1
  && ts.isCallExpression(node.arguments[0]) && safeName(node.arguments[0].expression) === 'url.fileURLToPath'
  && node.arguments[0].arguments.length === 1 && isImportMetaUrl(node.arguments[0].arguments[0]));
const resolvedImportMetaDir = node => {
  if (!node || !ts.isCallExpression(node) || safeName(node.expression) !== 'path.resolve' || node.arguments.length !== 2) return null;
  if (!isImportMetaDirname(node.arguments[0])) return null;
  const rel = text(node.arguments[1]);
  return rel !== null && !rel.startsWith('/') && !/^[A-Za-z]:/.test(rel) ? rel : null;
};
const name = node => {
  const value = !node ? '' : ts.isIdentifier(node) ? (aliases.get(node.text) || node.text)
    : ts.isCallExpression(node) && name(node.expression) === 'require' && node.arguments.length === 1
      && ['process', 'node:process'].includes(text(node.arguments[0])) ? 'process'
    : ts.isPropertyAccessExpression(node) ? name(node.expression) + '.' + node.name.text
    : ts.isElementAccessExpression(node) && text(node.argumentExpression) !== null
      ? name(node.expression) + '.' + text(node.argumentExpression) : '';
  return value.replace(/^(?:globalThis|global)\.(?=(?:process|require)(?:\.|$))/, '')
    .replace(/^process\.default(?=\.|$)/, 'process');
};
const literal = node => {
  if (ts.isStringLiteralLike(node)) return node.text;
  if (ts.isArrayLiteralExpression(node)) {
    const entries = node.elements.map(literal);
    return entries.every(entry => typeof entry === 'string') ? entries : undefined;
  }
  return undefined;
};
const spawnOperands = node => {
  if (!ts.isArrayLiteralExpression(node)) return null;
  const items = [];
  let fileAnchored = false;
  for (const el of node.elements) {
    const str = text(el);
    if (str !== null) { items.push(str); continue; }
    const rel = fileUrlToPathRelative(el);
    if (rel !== null && items.length === 0) { items.push(rel); fileAnchored = true; continue; }
    return null;
  }
  return { items, fileAnchored };
};
function bind(binding, prefix) {
  if (ts.isIdentifier(binding)) aliases.set(binding.text, prefix);
  else if (ts.isObjectBindingPattern(binding)) for (const item of binding.elements) {
    if (!ts.isIdentifier(item.name) || item.dotDotDotToken || (item.propertyName && !ts.isIdentifier(item.propertyName))) {
      error(item, 'unsupported reflective process/import binding');
    } else aliases.set(item.name.text, prefix + '.' + (item.propertyName || item.name).text);
  }
}
function imported(node, specifier) {
  const value = text(specifier);
  if (value === null) error(node, 'unresolved computed JavaScript import');
  else result.imports.push([line(node), value]);
}
function options(node) {
  if (!node) return {};
  if (!ts.isObjectLiteralExpression(node)) throw new Error('unresolved JavaScript process options');
  const result = {};
  for (const entry of node.properties) {
    if (!ts.isPropertyAssignment(entry) || ts.isComputedPropertyName(entry.name))
      throw new Error('unresolved JavaScript process option');
    const key = entry.name.text;
    if (key === 'cwd') {
      const lit = text(entry.initializer);
      if (lit !== null) result.cwd = lit;
      else if (ts.isIdentifier(entry.initializer) && dirVars.has(entry.initializer.text)) {
        result.cwd = dirVars.get(entry.initializer.text);
        result.cwdBase = 'file';
      } else throw new Error('unresolved JavaScript process cwd');
    } else if (['env', 'shell', 'execPath', 'execArgv'].includes(key)) {
      throw new Error('unsupported JavaScript process resolution option: ' + key);
    }
  }
  return result;
}
function staticConfig(node) {
  if (text(node) !== null || ts.isObjectLiteralExpression(node)) return true;
  if (ts.isAsExpression(node) || ts.isSatisfiesExpression(node) || ts.isParenthesizedExpression(node)) return staticConfig(node.expression);
  if (ts.isSpreadElement(node)) return staticConfig(node.expression);
  if (ts.isArrayLiteralExpression(node)) return node.elements.every(staticConfig);
  if (ts.isConditionalExpression(node)) return staticConfig(node.whenTrue) && staticConfig(node.whenFalse);
  return false;
}
function branches(node) {
  if (!node) return [];
  if (ts.isParenthesizedExpression(node)) return branches(node.expression);
  if (ts.isConditionalExpression(node)) return [...branches(node.whenTrue), ...branches(node.whenFalse)];
  return [node];
}
function dataUrlImportTarget(specifier) {
  if (!specifier || !ts.isTemplateExpression(specifier)) return null;
  if (specifier.head.text !== 'data:text/javascript;charset=utf-8,' || specifier.templateSpans.length !== 1) return null;
  const span = specifier.templateSpans[0];
  if (span.literal.text !== '') return null;
  const expr = span.expression;
  if (!ts.isCallExpression(expr) || !ts.isIdentifier(expr.expression) || expr.expression.text !== 'encodeURIComponent'
      || expr.arguments.length !== 1 || !ts.isIdentifier(expr.arguments[0])) return null;
  return dataUrlParams.get(expr.arguments[0].text) || null;
}
function unwrapGitWrapperBody(body, paramName) {
  let expr = body;
  if (ts.isCallExpression(expr) && ts.isPropertyAccessExpression(expr.expression)
      && expr.expression.name.text === 'trim' && expr.arguments.length === 0) {
    expr = expr.expression.expression;
  }
  if (!ts.isCallExpression(expr) || name(expr.expression) !== 'child_process.execFileSync') return null;
  const args = expr.arguments || [];
  if (args.length < 2 || args.length > 3 || text(args[0]) !== 'git'
      || !ts.isIdentifier(args[1]) || args[1].text !== paramName) return null;
  try {
    const opts = options(args[2] && !ts.isFunctionLike(args[2]) ? args[2] : null);
    return { callNode: expr, opts };
  } catch {
    return null;
  }
}
function visit(node) {
  const scoped = ts.isBlock(node) || ts.isFunctionLike(node);
  const savedAliases = scoped ? new Map(aliases) : null;
  const savedSafeAliases = scoped ? new Map(safeAliases) : null;
  const savedCustomRequires = scoped ? new Map(customRequires) : null;
  const savedDirVars = scoped ? new Map(dirVars) : null;
  const savedFileReadVars = scoped ? new Map(fileReadVars) : null;
  const savedDataUrlParams = scoped ? new Map(dataUrlParams) : null;
  const savedGitHelpers = scoped ? new Map(gitHelpers) : null;
  if (ts.isFunctionLike(node)) for (const parameter of node.parameters || []) {
    if (ts.isIdentifier(parameter.name)) {
      aliases.delete(parameter.name.text);
      safeAliases.delete(parameter.name.text);
      customRequires.delete(parameter.name.text);
      dirVars.delete(parameter.name.text);
      fileReadVars.delete(parameter.name.text);
      gitHelpers.delete(parameter.name.text);
    }
  }
  if (ts.isImportDeclaration(node)) {
    imported(node, node.moduleSpecifier);
    const modSpec = text(node.moduleSpecifier);
    if (syntaxModules.has(modSpec) && node.importClause) {
      const moduleName = modSpec === '@playwright/test' ? 'playwright' : modSpec.replace('node:', '');
      const clause = node.importClause;
      if (clause.name) bind(clause.name, moduleName);
      const bindings = clause.namedBindings;
      if (bindings && ts.isNamespaceImport(bindings)) bind(bindings.name, moduleName);
      else if (bindings) for (const entry of bindings.elements) {
        const importedName = (entry.propertyName || entry.name).text;
        aliases.set(entry.name.text, importedName === 'default' && processModules.has(modSpec)
          ? moduleName : moduleName + '.' + importedName);
      }
    } else if (safeUtilityModules.has(modSpec) && node.importClause) {
      const moduleName = modSpec.replace('node:', '');
      const clause = node.importClause;
      if (clause.name && ts.isIdentifier(clause.name)) safeAliases.set(clause.name.text, moduleName);
      const bindings = clause.namedBindings;
      if (bindings && ts.isNamespaceImport(bindings)) safeAliases.set(bindings.name.text, moduleName);
      else if (bindings) for (const entry of bindings.elements) {
        const importedName = (entry.propertyName || entry.name).text;
        safeAliases.set(entry.name.text, moduleName + '.' + importedName);
      }
    }
  }
  if (ts.isExportDeclaration(node) && node.moduleSpecifier) {
    imported(node, node.moduleSpecifier);
    if (processModules.has(text(node.moduleSpecifier))) error(node, 'unsupported JavaScript process API re-export');
  }
  if (ts.isImportEqualsDeclaration(node) && ts.isExternalModuleReference(node.moduleReference)) {
    imported(node, node.moduleReference.expression);
    if (processModules.has(text(node.moduleReference.expression)))
      bind(node.name, text(node.moduleReference.expression).replace('node:', ''));
  }
  if (ts.isVariableDeclaration(node) && node.initializer) {
    const init = node.initializer;
    const isConst = Boolean(node.parent && ts.isVariableDeclarationList(node.parent)
      && (node.parent.flags & ts.NodeFlags.Const) !== 0);
    if (isConst && ts.isIdentifier(node.name)) {
      // Bound `const r = createRequire(new URL('./.../package.json', import.meta.url))`
      if (ts.isCallExpression(init) && name(init.expression) === 'module.createRequire'
          && init.arguments.length === 1) {
        const rel = newRelativeImportMetaUrl(init.arguments[0]);
        if (rel !== null && (rel === './package.json' || rel.endsWith('/package.json'))) {
          approvedCalls.add(init);
          customRequires.set(node.name.text, rel);
          aliases.delete(node.name.text);
        }
      }
      // Bound `const root = resolve(dirname(fileURLToPath(import.meta.url)), '../../..')`
      const resolvedDir = resolvedImportMetaDir(init);
      if (resolvedDir !== null) {
        dirVars.set(node.name.text, resolvedDir);
      }
      // Bound `const src = await readFile(new URL('./.../file.js', import.meta.url), 'utf8')`
      if (ts.isAwaitExpression(init) && ts.isCallExpression(init.expression)
          && safeName(init.expression.expression) === 'fs/promises.readFile'
          && init.expression.arguments.length >= 1) {
        const rel = newRelativeImportMetaUrl(init.expression.arguments[0]);
        if (rel !== null && /\.[cm]?js$/.test(rel)) {
          fileReadVars.set(node.name.text, rel);
        }
      }
      // Bound `const git = (...args) => execFileSync('git', args, opts).trim()`
      if (ts.isArrowFunction(init) && init.parameters.length === 1 && init.parameters[0].dotDotDotToken
          && ts.isIdentifier(init.parameters[0].name)) {
        const wrapped = unwrapGitWrapperBody(init.body, init.parameters[0].name.text);
        if (wrapped !== null) {
          approvedCalls.add(wrapped.callNode);
          gitHelpers.set(node.name.text, wrapped.opts);
        }
      }
    }
    if (ts.isCallExpression(init) && name(init.expression) === 'require' && text(init.arguments[0]) !== null) {
      if (processModules.has(text(init.arguments[0]))) bind(node.name, text(init.arguments[0]).replace('node:', ''));
    } else if (!approvedCalls.has(init)) {
      const target = name(init);
      if (/^(?:child_process|worker_threads|module|vm|process)(?:\.|$)/.test(target)
          || ['globalThis', 'global', 'require', 'eval', 'Function', 'globalThis.eval', 'global.eval', 'globalThis.Function', 'global.Function', 'process.chdir', 'process.dlopen', 'process.getBuiltinModule'].includes(target)) bind(node.name, target);
    }
  }
  if (ts.isStringLiteralLike(node)) result.literals.push([line(node), node.text]);
  if (ts.isPropertyAssignment(node) && ['globalSetup', 'globalTeardown', 'testDir', 'tsconfig'].includes(node.name.text)) {
    if (text(node.initializer) === null) error(node, 'unresolved computed JavaScript test configuration');
  }
  if (ts.isPropertyAssignment(node) && node.name.text === 'reporter' && !staticConfig(node.initializer))
    error(node, 'unresolved computed JavaScript reporter configuration');
  if (ts.isPropertyAssignment(node) && node.name.text === 'webServer') {
    const servers = branches(node.initializer).flatMap(server =>
      ts.isArrayLiteralExpression(server) ? server.elements : [server]);
    for (const server of servers) {
      if (ts.isVoidExpression(server) && ts.isNumericLiteral(server.expression) && server.expression.text === '0') continue;
      if (!ts.isObjectLiteralExpression(server)) { error(node, 'unresolved JavaScript webServer configuration'); continue; }
      const entries = new Map(server.properties.map(property => [property.name?.text, property.initializer]));
      if (server.properties.some(property => !ts.isPropertyAssignment(property) || ts.isComputedPropertyName(property.name))
          || entries.has('__proto__') || entries.size !== server.properties.length) {
        error(node, 'unresolved JavaScript webServer configuration');
        continue;
      }
      const commands = branches(entries.get('command')).map(text);
      if (!commands.length || commands.includes(null)) error(node, 'unresolved computed JavaScript webServer command');
      else if (entries.has('cwd') && text(entries.get('cwd')) === null) error(node, 'unresolved JavaScript webServer cwd');
      else for (const command of commands)
        result.commands.push({ line: line(node), command, ...(entries.has('cwd') ? {cwd: text(entries.get('cwd'))} : {}) });
    }
  }
  // Bind `page.evaluate(async param => { ... import(`data:text/javascript;charset=utf-8,${encodeURIComponent(param)}`) ... }, readFileVar)`
  let boundEvalParam = null;
  if (ts.isCallExpression(node) && ts.isPropertyAccessExpression(node.expression)
      && node.expression.name.text === 'evaluate' && node.arguments.length === 2
      && ts.isFunctionLike(node.arguments[0]) && node.arguments[0].parameters.length === 1
      && ts.isIdentifier(node.arguments[0].parameters[0].name)
      && ts.isIdentifier(node.arguments[1]) && fileReadVars.has(node.arguments[1].text)) {
    boundEvalParam = [node.arguments[0].parameters[0].name.text, fileReadVars.get(node.arguments[1].text)];
  }
  if ((ts.isCallExpression(node) || ts.isNewExpression(node)) && !approvedCalls.has(node)) {
    const target = name(node.expression);
    const args = node.arguments || [];
    const customReqAnchor = ts.isIdentifier(node.expression) ? customRequires.get(node.expression.text)
      : ts.isPropertyAccessExpression(node.expression) && node.expression.name.text === 'resolve'
        && ts.isIdentifier(node.expression.expression) ? customRequires.get(node.expression.expression.text) : null;
    const gitHelperOpts = ts.isIdentifier(node.expression) ? gitHelpers.get(node.expression.text) : null;
    if (customReqAnchor) {
      if (args.length !== 1) error(node, 'unsupported JavaScript import arguments');
      else {
        const spec = text(args[0]);
        if (spec === null) error(node, 'unresolved computed JavaScript import');
        else result.imports.push([line(node), spec, customReqAnchor]);
      }
    } else if (gitHelperOpts) {
      const operands = args.map(text);
      const safeGitVerbs = new Set(['rev-parse', 'status', 'diff', 'ls-files', 'ls-tree', 'cat-file', 'show']);
      if (!operands.length || operands.includes(null)) error(node, 'unresolved computed JavaScript process arguments');
      else if (!(safeGitVerbs.has(operands[0]) || (operands[0] === 'remote' && operands[1] === 'get-url'))
               || operands.some(op => op === '--ext-diff' || op === '--textconv'))
        error(node, 'unsupported JavaScript Git operation');
      else result.commands.push({ line: line(node), argv: ['git', ...operands], ...gitHelperOpts });
    } else if (['defineConfig', 'playwright.defineConfig'].includes(target)) {
      if (args.length !== 1 || !ts.isObjectLiteralExpression(args[0])) error(node, 'unresolved JavaScript test configuration object');
    } else if (node.expression.kind === ts.SyntaxKind.ImportKeyword || ['require', 'require.resolve', 'module.require'].includes(target)) {
      if (args.length !== 1) error(node, 'unsupported JavaScript import arguments');
      else {
        const dataTarget = node.expression.kind === ts.SyntaxKind.ImportKeyword ? dataUrlImportTarget(args[0]) : null;
        if (dataTarget !== null) {
          result.imports.push([line(node), dataTarget]);
        } else {
          imported(node, args[0]);
          if (node.expression.kind === ts.SyntaxKind.ImportKeyword && processModules.has(text(args[0])))
            error(node, 'unsupported dynamic JavaScript process-module import');
          if (target === 'require' && processModules.has(text(args[0]))
              && !(ts.isVariableDeclaration(node.parent) && node.parent.initializer === node)
              && !(['process', 'node:process'].includes(text(args[0]))
                && (ts.isPropertyAccessExpression(node.parent) || ts.isElementAccessExpression(node.parent))
                && ['process.env', 'process.argv', 'process.exit'].includes(name(node.parent))))
            error(node, 'unsupported inline JavaScript process-module require');
        }
      }
    } else if (reflectiveProcess(target) || ['eval', 'Function', 'globalThis.eval', 'global.eval', 'globalThis.Function', 'global.Function', 'module.createRequire'].includes(target)) {
      error(node, 'unsupported reflective JavaScript execution: ' + target);
    } else if (target.startsWith('vm.')) {
      error(node, 'unresolved JavaScript VM/config execution');
    } else if (target.startsWith('worker_threads.') || target === 'Worker') {
      error(node, 'unsupported JavaScript worker execution');
    } else if (target.startsWith('child_process.')) {
      try {
        const api = target.slice('child_process.'.length);
        if (['exec', 'execSync'].includes(api)) {
          const command = text(args[0]);
          if (command === null) throw new Error('unresolved computed JavaScript process command');
          result.commands.push({line: line(node), command, ...options(args[1] && !ts.isFunctionLike(args[1]) ? args[1] : null)});
        } else if (['execFile', 'execFileSync', 'spawn', 'spawnSync'].includes(api)) {
          const command = text(args[0]) ?? (name(args[0]) === 'process.execPath' ? 'node' : null);
          const parsedOps = args[1] ? spawnOperands(args[1]) : { items: [], fileAnchored: false };
          if (command === null || !parsedOps) throw new Error('unresolved computed JavaScript process arguments');
          result.commands.push({
            line: line(node),
            argv: [command, ...parsedOps.items],
            ...(parsedOps.fileAnchored ? { base: 'file' } : {}),
            ...options(args[2] && !ts.isFunctionLike(args[2]) ? args[2] : null),
          });
        } else throw new Error('unsupported JavaScript process API: ' + target);
      } catch (failure) { error(node, failure.message); }
    } else if (['Object.assign', 'Object.defineProperty', 'Reflect.set', 'Reflect.defineProperty'].includes(target) && name(args[0]) === 'process.env') {
      error(node, 'unsupported JavaScript environment mutation affecting resolution');
    } else if (ts.isElementAccessExpression(node.expression) && /^(?:child_process|module|worker_threads)$/.test(name(node.expression.expression))) {
      error(node, 'unresolved reflective JavaScript process/import API');
    }
  }
  if (ts.isElementAccessExpression(node)
      && (/^(?:child_process|module|worker_threads|vm|process)$/.test(name(node.expression)) || reflectiveProcess(name(node.expression)))
      && text(node.argumentExpression) === null) error(node, 'unresolved reflective JavaScript process/import API');
  if (ts.isIdentifier(node) || ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
    const target = name(node);
    const isCustomReqOrGit = ts.isIdentifier(node) && (customRequires.has(node.text) || gitHelpers.has(node.text));
    if (isCustomReqOrGit || ['process', 'globalThis', 'global'].includes(target) || reflectiveProcess(target) || /^(?:child_process|worker_threads|module|vm)(?:\.|$)/.test(target) || ['require', 'eval', 'Function', 'globalThis.eval', 'global.eval', 'globalThis.Function', 'global.Function', 'process.chdir', 'process.dlopen', 'process.getBuiltinModule'].includes(target)) {
      const parent = node.parent;
      const declaration = (ts.isVariableDeclaration(parent) && (parent.name === node || parent.initializer === node))
        || (ts.isModuleDeclaration(parent) && parent.name === node && (parent.flags & ts.NodeFlags.GlobalAugmentation) !== 0)
        || ts.isImportClause(parent) || ts.isImportSpecifier(parent) || ts.isNamespaceImport(parent) || ts.isImportEqualsDeclaration(parent)
        || ts.isBindingElement(parent) || ts.isPropertyAccessExpression(parent) || ts.isElementAccessExpression(parent)
        || ts.isPropertyAssignment(parent) && parent.name === node;
      const invocation = (ts.isCallExpression(parent) || ts.isNewExpression(parent)) && parent.expression === node;
      if (!declaration && !invocation) error(node, 'unsupported JavaScript process/import API escape');
    }
  }
  const mutation = ts.isDeleteExpression(node) ? node.expression
    : ts.isBinaryExpression(node) && node.operatorToken.kind >= ts.SyntaxKind.FirstAssignment
      && node.operatorToken.kind <= ts.SyntaxKind.LastAssignment ? node.left : null;
  if (mutation) {
    const target = name(mutation);
    if (target === 'process.env' || /^process\.env\.(?:PATH|NODE_PATH|NODE_OPTIONS)$/.test(target)
        || (/^process\.env$/.test(name(mutation.expression)) && !target))
      error(node, 'unsupported JavaScript environment change affecting resolution');
  }
  if (boundEvalParam) {
    const prev = dataUrlParams.get(boundEvalParam[0]);
    dataUrlParams.set(boundEvalParam[0], boundEvalParam[1]);
    ts.forEachChild(node, visit);
    if (prev === undefined) dataUrlParams.delete(boundEvalParam[0]);
    else dataUrlParams.set(boundEvalParam[0], prev);
  } else {
    ts.forEachChild(node, visit);
  }
  if (scoped) {
    aliases.clear(); for (const entry of savedAliases) aliases.set(...entry);
    safeAliases.clear(); for (const entry of savedSafeAliases) safeAliases.set(...entry);
    customRequires.clear(); for (const entry of savedCustomRequires) customRequires.set(...entry);
    dirVars.clear(); for (const entry of savedDirVars) dirVars.set(...entry);
    fileReadVars.clear(); for (const entry of savedFileReadVars) fileReadVars.set(...entry);
    dataUrlParams.clear(); for (const entry of savedDataUrlParams) dataUrlParams.set(...entry);
    gitHelpers.clear(); for (const entry of savedGitHelpers) gitHelpers.set(...entry);
  }
}
for (const diagnostic of file.parseDiagnostics) error(file, 'invalid JavaScript/TypeScript syntax: ' + ts.flattenDiagnosticMessageText(diagnostic.messageText, ' '));
visit(file);
process.stdout.write(JSON.stringify(result));
