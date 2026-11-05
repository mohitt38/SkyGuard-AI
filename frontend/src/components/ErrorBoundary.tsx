import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  message: string | null;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { message: null };

  static getDerivedStateFromError(error: Error): State {
    return { message: error.message };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error(error, info.componentStack);
  }

  render() {
    if (!this.state.message) return this.props.children;
    return (
      <article className="bg-surface-card rounded-xl p-space-lg shadow-sm mt-space-lg">
        <h2 className="font-headline-md text-primary">This page failed to render</h2>
        <p className="font-body-sm text-on-surface-variant mt-2">{this.state.message}</p>
        <button
          type="button"
          className="mt-4 px-3 py-2 rounded-lg bg-primary text-on-primary font-label-ui"
          onClick={() => this.setState({ message: null })}
        >
          Try again
        </button>
      </article>
    );
  }
}
