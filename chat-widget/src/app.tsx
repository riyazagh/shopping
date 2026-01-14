import { ChatWidget } from "./components/ChatWidget";
import type { WidgetConfig } from "./types";

interface AppProps {
  config: WidgetConfig;
}

export function App({ config }: AppProps) {
  return <ChatWidget config={config} />;
}
