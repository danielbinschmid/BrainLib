import { Component, Prop, Watch } from "vue-property-decorator";
import { Editor as EditorView } from "@baklavajs/plugin-renderer-vue";
import { IMenuItem } from "@baklavajs/plugin-renderer-vue/dist/baklavajs-plugin-renderer-vue/src/components/ContextMenu.vue";
import { Node } from "@baklavajs/core";

export enum PipelineDesignerMode {
    META,
    DETAILED
}

@Component
export default class PipelineEditorView extends EditorView {
    @Prop({ default: PipelineDesignerMode.META })
    mode!: PipelineDesignerMode

    @Prop()
    createMetaNode!: () => Node;

    @Prop()
    createNode!: () => Node;

    @Watch("mode")
    updateContextMenu() {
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

    onContextMenuClick(action: string) {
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

    private addNode(node: Node): void {
        const viewNode = this.plugin.editor.addNode(node);
        (viewNode as any).position.x = this.contextMenu.x / this.plugin.scaling - this.plugin.panning.x;
        (viewNode as any).position.y = this.contextMenu.y / this.plugin.scaling - this.plugin.panning.y;
    }
}