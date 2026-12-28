package mclos;
import java.lang.instrument.*;
import java.security.ProtectionDomain;
import java.nio.file.*;
import jdk.internal.org.objectweb.asm.*;

// The SPI mirror has no RandR connector. Expose the actual X framebuffer
// as one fixed fullscreen mode instead of trying to reconfigure HDMI.
public class Panel implements ClassFileTransformer, Opcodes {
    static long since = System.nanoTime();
    static int frames;
    static String path;
    public static void premain(String output, Instrumentation inst) {
        path = output;
        inst.addTransformer(new Panel());
    }
    public static void frame() {
        frames++;
        long now = System.nanoTime();
        if (now-since < 1000000000L) return;
        try {
            String fps = Long.toString(Math.round(frames*1e9/(now-since)));
            Files.write(Paths.get(path), fps.getBytes("US-ASCII"));
        } catch (Exception ignored) {}
        frames=0;
        since=now;
    }
    public byte[] transform(ClassLoader loader,String name,Class<?> type,ProtectionDomain domain,byte[] bytes) {
        boolean glfw = "org/lwjgl/glfw/GLFW".equals(name);
        if (!glfw && !"org/lwjgl/opengl/Display".equals(name) && !"org/lwjgl/opengl/LinuxDisplay".equals(name)) return null;
        ClassReader input = new ClassReader(bytes);
        ClassWriter out = new ClassWriter(input,ClassWriter.COMPUTE_MAXS);
        input.accept(new ClassVisitor(ASM9,out) {
            public MethodVisitor visitMethod(int access,String method,String desc,String sig,String[] ex) {
                MethodVisitor v=super.visitMethod(access,method,desc,sig,ex);
                if ((glfw && method.equals("glfwSwapBuffers")) || (!glfw && method.equals("swapBuffers") && desc.equals("()V"))) return new MethodVisitor(ASM9,v) {
                    public void visitInsn(int op) {
                        if(op==RETURN) super.visitMethodInsn(INVOKESTATIC,"mclos/Panel","frame","()V",false);
                        super.visitInsn(op);
                    }
                };
                String mode="org/lwjgl/opengl/DisplayMode";
                switch(method) {
                    case "getBestDisplayModeExtension":
                        v.visitCode(); v.visitIntInsn(BIPUSH,11); v.visitInsn(IRETURN); break;
                    case "getAvailableDisplayModes":
                        if(!name.endsWith("/LinuxDisplay")) return v;
                        v.visitCode(); v.visitInsn(ICONST_1); v.visitTypeInsn(ANEWARRAY,mode);
                        v.visitInsn(DUP); v.visitInsn(ICONST_0);
                        v.visitTypeInsn(NEW,mode); v.visitInsn(DUP);
                        v.visitLdcInsn(Integer.getInteger("panel.w",480));
                        v.visitLdcInsn(Integer.getInteger("panel.h",270));
                        v.visitIntInsn(BIPUSH,24); v.visitIntInsn(BIPUSH,60);
                        v.visitMethodInsn(INVOKESPECIAL,mode,"<init>","(IIII)V",false);
                        v.visitInsn(AASTORE); v.visitInsn(ARETURN); break;
                    case "switchDisplayModeOnTmpDisplay":
                        v.visitCode(); v.visitInsn(RETURN); break;
                    case "getCurrentGammaRamp":
                        v.visitCode(); v.visitInsn(ACONST_NULL); v.visitInsn(ARETURN); break;
                    default: return v;
                }
                v.visitMaxs(0,0); v.visitEnd(); return null;
            }
        },0);
        return out.toByteArray();
    }
}

