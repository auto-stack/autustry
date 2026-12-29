import java.io.IOException;
import java.util.Set;
import javax.annotation.processing.AbstractProcessor;
import javax.annotation.processing.RoundEnvironment;
import javax.annotation.processing.SupportedAnnotationTypes;
import javax.annotation.processing.SupportedSourceVersion;
import javax.lang.model.SourceVersion;
import javax.lang.model.element.Modifier;
import javax.lang.model.element.TypeElement;
import javax.lang.model.util.ElementFilter;
import javax.tools.Diagnostic;

@SupportedAnnotationTypes("Inspect")
@SupportedSourceVersion(SourceVersion.RELEASE_17)
public final class SchemaProcessor extends AbstractProcessor {
    private static int signature(int columns, boolean hasUnit) {
        return columns * 10 + (hasUnit ? 1 : 0);
    }

    @Override
    public boolean process(Set<? extends TypeElement> annotations, RoundEnvironment round) {
        for (var type : round.getElementsAnnotatedWith(Inspect.class)) {
            var fields = ElementFilter.fieldsIn(type.getEnclosedElements()).stream()
                    .filter(f -> !f.getModifiers().contains(Modifier.STATIC)).toList();
            boolean hasUnit = fields.stream().anyMatch(f -> f.getSimpleName().contentEquals("unit"));
            int code = signature(fields.size(), hasUnit);
            try (var out = processingEnv.getFiler().createSourceFile("ReadingInfo", type).openWriter()) {
                out.write("final class ReadingInfo { static int code() { return " + code + "; } }\n");
            } catch (IOException error) {
                processingEnv.getMessager().printMessage(Diagnostic.Kind.ERROR, error.toString(), type);
            }
        }
        return true;
    }
}
