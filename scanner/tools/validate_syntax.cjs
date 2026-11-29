const fs = require("fs");
const path = require("path");

try {
    const ts = require("typescript");

    const filename = process.argv[2] || "sample.js";
    const extension = path.extname(filename).toLowerCase();

    const scriptKinds = {
        ".js": ts.ScriptKind.JS,
        ".jsx": ts.ScriptKind.JSX,
        ".ts": ts.ScriptKind.TS,
        ".tsx": ts.ScriptKind.TSX,
    };

    const scriptKind = scriptKinds[extension];

    if (scriptKind === undefined) {
        throw new Error(`Unsupported file extension: ${extension}`);
    }

    const code = fs.readFileSync(0, "utf8");

    const sourceFile = ts.createSourceFile(
        filename,
        code,
        ts.ScriptTarget.Latest,
        true,
        scriptKind
    );

    const diagnostics = sourceFile.parseDiagnostics.map((diagnostic) => {
        const position = diagnostic.file
            ? diagnostic.file.getLineAndCharacterOfPosition(diagnostic.start || 0)
            : null;

        return {
            message: ts.flattenDiagnosticMessageText(
                diagnostic.messageText,
                "\n"
            ),
            line: position ? position.line + 1 : null,
            column: position ? position.character + 1 : null,
        };
    });

    process.stdout.write(JSON.stringify({
        available: true,
        valid: diagnostics.length === 0,
        diagnostics,
    }));

} catch (error) {
    process.stdout.write(JSON.stringify({
        available: false,
        valid: false,
        error: error.message,
    }));

    process.exitCode = 1;
}
