import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import org.matheclipse.core.eval.ExprEvaluator;
import org.matheclipse.core.expression.F;
import org.matheclipse.core.interfaces.IExpr;

/** What Symja 3.2.0 makes of each line of a file: IN OUT [parse|eval] [SECONDS]. A line of OUT: input TAB result as text TAB result as FullForm, or "!" and why. */
public class Ref {
	static ExprEvaluator util;
	static String one(final String s) { return s.replace("\\\n", "").replace("\r", "").replace("\n", " ").replace("\t", " "); }
	public static void main(final String[] a) throws Exception {
		F.await();
		final boolean parse = a.length > 2 && a[2].equals("parse"); final long limit = a.length > 3 ? Long.parseLong(a[3]) : 10;
		final List<String> out = new ArrayList<>(); final java.io.PrintStream quiet = System.err;
		util = new ExprEvaluator(true, (short) 100); ExecutorService pool = Executors.newSingleThreadExecutor(r -> { final Thread t = new Thread(null, r, "eval", 64 << 20); t.setDaemon(true); return t; });
		int late = 0;
		for (final String line : Files.readAllLines(Path.of(a[0]), StandardCharsets.UTF_8)) {
			if (line.isBlank()) continue;
			final Future<String> f = pool.submit(() -> { final IExpr x = parse ? util.parse(line) : util.eval(line); return one(x.toString()) + "\t" + one(x.fullFormString()); });
			String r;
			try { r = f.get(limit, TimeUnit.SECONDS); }
			catch (final TimeoutException e) { f.cancel(true); late++; r = "!\ttakes longer than " + limit + " s"; pool.shutdownNow(); util = new ExprEvaluator(true, (short) 100); pool = Executors.newSingleThreadExecutor(q -> { final Thread t = new Thread(null, q, "eval", 64 << 20); t.setDaemon(true); return t; }); }
			catch (final ExecutionException e) { r = "!\t" + one(String.valueOf(e.getCause())); }
			out.add(line + "\t" + r);
		}
		Files.write(Path.of(a[1]), out, StandardCharsets.UTF_8); System.out.println(out.size() + " lines, " + late + " too late"); System.exit(0);
	}
}
