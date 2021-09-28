<template>
    <v-card :id="data.id" :class="classes" :style="styles" :elevation="elevation">
        <div class="__title" @mousedown.self.stop="startDrag" @contextmenu.self.prevent="openContextMenu">
            <div 
                class="node-title-container" 
                @mousedown.self.stop="startDrag" 
                @contextmenu.self.prevent="openContextMenu"
            >
                <span 
                    style="pointer-events: none"
                    class="title-text body-1"
                    v-if="!renaming"
                >
                    {{ data.name }}
                </span>
                <v-text-field
                    class="title-text no-underline my-0 py-0 white-v-text-field"
                    color="white"
                    v-else
                    v-model="tempName"
                    placeholder="Node Name"
                    v-click-outside="doneRenaming"
                    @keydown.enter="doneRenaming"
                />
                <v-icon 
                    v-if="data.isBeginNode"
                    class="ml-3"
                    style="pointer-events: none"
                    color="white"
                >
                    mdi-arrow-expand-right
                </v-icon>
                <v-icon 
                    v-if="data.isEndNode"
                    class="ml-3"
                    style="pointer-events: none"
                    color="white"
                >
                    mdi-arrow-collapse-right
                </v-icon>
            </div>

            <component
                :is="plugin.components.contextMenu"
                v-model="contextMenu.show"
                :x="contextMenu.x"
                :y="contextMenu.y"
                :items="contextMenu.items"
                @click="onContextMenu"
            ></component>
        </div>

        <div class="__content">
            <!-- Options -->
            <div class="__options">
                <template v-for="[name, option] in data.options">
                    <component
                        :is="plugin.components.nodeOption"
                        :key="name"
                        :name="name"
                        :option="option"
                        :componentName="option.optionComponent"
                        :node="data"
                        @openSidebar="openSidebar(name)"
                        class="mb-3"
                    ></component>
                </template>
            </div>

            <div class="input-output-container">
                <!-- Inputs -->
                <div class="__inputs column mr-1">
                    <component
                        :class="{
                            'body-1': true,
                            'error-interface': isErrorInputInterface(name)
                        }"
                        :is="plugin.components.nodeInterface"
                        v-for="(input, name) in data.inputInterfaces"
                        :key="input.id"
                        :name="name"
                        :data="input"
                    ></component>
                </div>
                <!-- Outputs -->
                <div class="__outputs column ml-1">
                    <component
                        :class="{
                            'body-1': true,
                            'error-interface': isErrorOutputInterface(name)
                        }"
                        :is="plugin.components.nodeInterface"
                        v-for="(output, name) in data.outputInterfaces"
                        :key="output.id"
                        :name="name"
                        :data="output"
                    ></component>
                </div>
            </div>
        </div>
    </v-card>
</template>

<script lang="ts">
import { Component, Vue, Prop, Inject } from "vue-property-decorator";
import { ViewPlugin } from "@baklavajs/plugin-renderer-vue";
import { DetailedNode } from "../../pipeline/DetailedNode";
interface IPosition {
    x: number;
    y: number;
}

/**
 * Custom Node component which displays input and output
 * adapters beside each other, can limitate rename support
 * and show an additioonal icon in the title bar, also uses
 * vuetify text classes
 */
@Component({
})
export default class NodeView extends Vue {
    @Prop({ type: Object })
    data!: any;
    @Prop({ type: Boolean, default: false })
    selected!: boolean;
    @Inject("plugin")
    plugin!: ViewPlugin;
    @Inject("selectedNodeViews")
    selectedNodeViews!: NodeView[];
    /**
     * Used to mark a node as begin node
     */
    @Inject("markAsBeginNode")
    markAsBeginNode!: (node: DetailedNode) => any;
    /**
     * Used to mark a node as end node
     */
    @Inject("markAsEndNode")
    markAsEndNode!: (node: DetailedNode) => any;
    isDragging = false;
    draggingStartPosition: IPosition | null = null;
    draggingStartPoint: IPosition | null = null;
    renaming = false;
    tempName = "";
    contextMenu = {
        show: false,
        x: 0,
        y: 0,
        items: [
            { value: "rename", label: "Rename", disabledFunction: () => !this.data.canEditName },
            { value: "delete", label: "Delete", disabledFunction: () => !this.data.canBeRemoved },
            { value: "markAsBeginNode", label: "Mark as begin node", disabledFunction: () => this.data.type != "DetailedNode" },
            { value: "markAsEndNode", label: "Mark as end node", disabledFunction: () => this.data.type != "DetailedNode" },
        ],
    };
    get elevation(): number {
        if (this.isDragging) {
            return 24;
        } else if (this.selected) {
            return 15;
        } else {
            return 5;
        }
    }
    get classes() {
        return {
            "node": true,
            "--selected": this.selected,
            "--dragging": this.isDragging,
            "--two-column": !!this.data.twoColumn,
            [`--type-${this.data.type.replace(" ", "-")}`]: true,
            [this.data.customClasses]: true,
        };
    }
    get styles() {
        return {
            top: `${this.data.position.y}px`,
            left: `${this.data.position.x}px`,
            width: `${this.data.width}px`,
        };
    }
    mounted() {
        this.data.events.addInterface.addListener(this, () => this.update());
        this.data.events.removeInterface.addListener(this, () => this.update());
        this.data.events.addOption.addListener(this, () => this.update());
        this.data.events.removeOption.addListener(this, () => this.update());
        this.plugin.hooks.renderNode.execute(this);
    }
    updated() {
        this.plugin.hooks.renderNode.execute(this);
    }
    beforeDestroy() {
        this.data.events.addInterface.removeListener(this);
        this.data.events.removeInterface.removeListener(this);
        this.data.events.addOption.removeListener(this);
        this.data.events.removeOption.removeListener(this);
    }
    update() {
        this.$forceUpdate();
    }
    startDrag(ev: MouseEvent) {
        this.select();
        if (this.selectedNodeViews.length === 0 || this.selectedNodeViews[0] === undefined) {
            this.selectedNodeViews.splice(0, this.selectedNodeViews.length);
            this.selectedNodeViews.push(this);
        }
        this.selectedNodeViews.forEach((elem: any) => {
            elem.draggingStartPoint = {
                  x: ev.screenX,
                  y: ev.screenY,
            };
            elem.draggingStartPosition = {
                  x: elem.data.position.x,
                  y: elem.data.position.y,
            };
            document.addEventListener("mousemove", elem.handleMove);
            document.addEventListener("mouseup", elem.stopDrag);
        });
    }
    select() {
        this.$emit("select", this);
    }
    stopDrag() {
        this.isDragging = false;
        this.selectedNodeViews.forEach((elem: any) => {
            elem.draggingStartPoint = null;
            elem.draggingStartPosition = null;
            document.removeEventListener("mousemove", elem.handleMove);
            document.removeEventListener("mouseup", elem.stopDrag);
        });
    }
    handleMove(ev: MouseEvent) {
        this.isDragging = true;
        this.selectedNodeViews.forEach((elem: any) => {
            if (elem.draggingStartPoint) {
                const dx = ev.screenX - elem.draggingStartPoint.x;
                const dy = ev.screenY - elem.draggingStartPoint.y;
                elem.data.position.x = elem.draggingStartPosition.x + dx / elem.plugin.scaling;
                elem.data.position.y = elem.draggingStartPosition.y + dy / elem.plugin.scaling;
            }
        });
    }
    openContextMenu(ev: MouseEvent) {
        this.contextMenu.show = true;
        this.contextMenu.x = ev.offsetX;
        this.contextMenu.y = ev.offsetY;
    }
    onContextMenu(action: string) {
        switch (action) {
            case "delete":
                this.plugin.editor.removeNode(this.data);
                break;
            case "rename":
                this.tempName = this.data.name;
                this.renaming = true;
                break;
            case "markAsBeginNode":
                this.markAsBeginNode(this.data);
                break;
            case "markAsEndNode":
                this.markAsEndNode(this.data);
                break;
        }
    }
    doneRenaming() {
        this.data.name = this.tempName;
        this.renaming = false;
    }
    openSidebar(optionName: string) {
        this.plugin.sidebar.nodeId = this.data.id;
        this.plugin.sidebar.optionName = optionName;
        this.plugin.sidebar.visible = true;
    }
    isErrorInputInterface(interfaceName: string): boolean {
        return this.data.errorInputInterfaces?.has(interfaceName) ?? false;
    }
    isErrorOutputInterface(interfaceName: string): boolean {
        return this.data.errorOutputInterfaces?.has(interfaceName) ?? false;
    }
}
</script>
<style>
.input-output-container {
    display: grid;
    grid-template-columns: repeat(2, auto);
    width: 100%;
}

.column {
    min-width: 0px;
}

.column span {
    text-overflow: ellipsis;
    overflow: hidden;
    display: block;
    white-space: nowrap;
}

.node-title-container {
    display: flex;
    overflow: hidden;
}
.title-text {
    flex: 1 1 0px;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}

.no-underline .v-text-field__details {
    display: none;
}
.no-underline {
    margin-top: 0 !important;
}

.white-v-text-field .v-input__slot::before  { 
    border-color: white !important; 
}
.white-v-text-field { 
    color: white !important; 
}
.white-v-text-field input {
    color: white !important;
}

.node {
    filter: unset !important;
}

.node-interface.--output {
    padding-right: 0.2em !important;
}

.node-interface.--input {
    padding-left: 0.2em !important;
}

.node-interface.--output .__port {
    right: -0.9em !important;
}

.node-interface.--input .__port {
    left: -0.9em !important; 
}

</style>