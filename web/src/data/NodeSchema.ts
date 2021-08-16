export interface NodeSchema {
    name: string,
    inputVariables: Record<string, string>,
    outputVariables: {
        case: string | null,
        variables: Record<string, string>
    }[],
    cases: (string | null)[]
}