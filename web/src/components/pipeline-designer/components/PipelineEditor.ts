import { Component, Prop, Watch } from "vue-property-decorator";
import { Editor as EditorView } from "@baklavajs/plugin-renderer-vue";
import { IMenuItem } from "@baklavajs/plugin-renderer-vue/dist/baklavajs-plugin-renderer-vue/src/components/ContextMenu.vue";
import { Node } from "@baklavajs/core";

/**
 * Mode of the PipelineDesigner
 */
export enum PipelineDesignerMode {
    /**The PipelineDesigner displays the complete MetaPipeline */
    META,
    /**The PipelineDesigner displays only one MetaNode in detailed view */
    DETAILED
}

/**
 * Custom EditorView which supports different context menus based on the current mode
 */
@Component
export default class PipelineEditorView extends EditorView {
    /**
     * Provided mode of the PipelineDesigner, defaults to META
     */
    @Prop({ default: PipelineDesignerMode.META })
    mode!: PipelineDesignerMode

    /**
     * Provided function which is called to create a new MetaNode
     */
    @Prop()
    createMetaNode!: () => Node;

    /**
     * Provided function which is called to create a new Node
     */
    @Prop()
    createNode!: () => Node;

    /**
     * Watches mode and updates the context menu based on it
     */
    @Watch("mode")
    updateContextMenu(): void {
        let addNodeMenu;
        if (this.mode == PipelineDesignerMode.META) {
            addNodeMenu = {
                label: "Add MetaNode",
                value: "addMetaNode"
            }
        } else {
            addNodeMenu = {
                label: "Add Node",
                value: "addNode"
            }
        }

        this.contextMenu.items = [
            addNodeMenu,
            {
                label: "Copy Nodes",
                value: "copy",
                disabledFunction: () => this.selectedNodes.length === 0,
            },
            {
                label: "Paste Nodes",
                value: "paste",
                disabledFunction: () => this.clipboard.isEmpty,
            },
        ] as IMenuItem[];
    }

    /**
     * Called when the context menu is clicked
     * @param action the item of the context menu which ws clicked
     */
    onContextMenuClick(action: string): void {
        if (action == "addMetaNode") {
            const node = this.createMetaNode()
            this.addNode(node);
        } else if (action == "addNode") {
            const node = this.createNode();
            this.addNode(node);
        } else {
            super.onContextMenuClick(action);
        }
    }

    /**
     * Adds the newly created node to the editor and sets the position
     * @param node The node to add
     */
    private addNode(node: Node): void {
        const viewNode = this.plugin.editor.addNode(node);
        (viewNode as any).position.x = this.contextMenu.x / this.plugin.scaling - this.plugin.panning.x;
        (viewNode as any).position.y = this.contextMenu.y / this.plugin.scaling - this.plugin.panning.y;
    }
}