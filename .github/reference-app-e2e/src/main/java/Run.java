import org.apache.catalina.startup.Tomcat;

/**
 * CI 用：ビルドした reference-app を組み込み Tomcat 11 で起動する。
 * 引数：展開済み WAR のディレクトリ
 */
public class Run {
    public static void main(String[] args) throws Exception {
        Tomcat tomcat = new Tomcat();
        tomcat.setPort(8080);
        tomcat.getConnector();
        tomcat.setBaseDir(System.getProperty("java.io.tmpdir") + "/reference-app-tomcat");
        tomcat.addWebapp("/todo", args[0]);
        tomcat.start();
        tomcat.getServer().await();
    }
}
