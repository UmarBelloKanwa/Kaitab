declare module 'react-katex' {
    import * as React from 'react';

    export interface KatexBaseProps {
        math: string;
        errorColor?: string;
        renderError?: (error: Error) => React.ReactNode;
    }

    export class InlineMath extends React.Component<KatexBaseProps> { }
    export class BlockMath extends React.Component<KatexBaseProps> { }
}
