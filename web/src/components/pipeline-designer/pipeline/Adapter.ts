import { BaseNode } from "./BaseNode";

/**
 * Base class for InputAdapter, OutputAdapter and ConfigAdapter
 * has a nodeId, which overrides the id for serialization
 */
export class Adapter extends BaseNode {

    /**
     * an id which can override the id for serialization
     */
    private _nodeId: string | undefined;

    /**
     * Gets _nodeId if available, otherwise the id of this Node
     */
    public get nodeId(): string {
        return this._nodeId ?? this.id;
    }

    /**
     * Creates a new Adapter
     * @param name the name (and type) of the Node
     * @param type the type of the Node
     * @param nodeId the override nodeId used for serialization
     */
    protected constructor(public type: string, public name: string, nodeId: string | undefined) {
        super();
        this._nodeId = nodeId;
    }
}