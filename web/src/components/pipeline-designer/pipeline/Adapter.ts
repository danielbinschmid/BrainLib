import { BaseNode } from "./BaseNode";

export class Adapter extends BaseNode {

    private _nodeId: string | undefined;

    public get nodeId(): string {
        return this._nodeId ?? this.id;
    }

    constructor(type: string, name: string, nodeId: string | undefined) {
        super(type);
        this._nodeId = nodeId;
        this.name = name;
    }
}