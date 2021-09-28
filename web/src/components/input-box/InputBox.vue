<template>
    <div>
        <single-input-box
            v-if="!isListType"
            :paramType="paramType"
            :value="value"
            :clearable="clearable"
            :filled="filled"
            :prependIcon="prependIcon"
            :label="label"
            :required="required"
            :disabled="disabled"
            @input="onSingleInput($event)"
            @submit="$emit('submit')"
        />
        <v-text-field
            v-if="isListType"
            :filled="filled"
            :prependIcon="prependIcon"
            :label="label"
            :value="listString"
            :error="listError"
            :rules="[!listError || 'Some elements are missing']"
            :clearable="clearable"
            :disabled="disabled"
            @focus="onListTextFieldFocus()"
            @click:clear.stop=""
        />
        <v-dialog
            v-model="listDialog"
            width="75%"
        >
            <v-card 
                class="pb-3"
            >
                <v-card-title>
                    <span class="title-span">
                        {{ label }}
                    </span>
                     <v-tooltip bottom>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                class="ml-3"
                                icon
                                v-bind="attrs"
                                v-on="on"
                                @click="importClipboard()"
                            >
                                <v-icon>
                                    mdi-clipboard-arrow-down
                                </v-icon>
                            </v-btn>
                        </template>
                        <span>Import from clipboard</span>
                    </v-tooltip>
                </v-card-title>
                <v-card-text>
                    <draggable 
                        v-model="listValue"
                        handle=".handle"
                        animation="100"
                    >
                        <div
                            v-for="(element, index) in listValue" :key="index" 
                            class="draggable-element"
                        >
                            <v-icon class="handle mr-3">
                                mdi-drag-horizontal
                            </v-icon>
                            <single-input-box
                                v-model="listValue[index]"
                                :paramType="elementType"
                                required
                                :filled="filled"
                                class="list-input-box"
                                @submit="onListKeydown(index)"
                                ref="listInputBox"
                            />
                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
                                        class="ml-3"
                                        icon
                                        v-bind="attrs"
                                        v-on="on"
                                        @click="removeListEntry(index)"
                                    >
                                        <v-icon>
                                            mdi-close-thick
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span>Delete</span>
                            </v-tooltip>
                        </div>
                    </draggable>
                </v-card-text>
                <div class="center-container">
                    <v-tooltip right>
                        <template v-slot:activator="{ on, attrs }">
                            <v-btn
                                icon
                                @click="addListEntry()"
                                v-bind="attrs"
                                v-on="on"
                            >
                                <v-icon>
                                    mdi-plus
                                </v-icon>
                            </v-btn>
                        </template>
                        <span>Add entry</span>
                    </v-tooltip>
                </div>
            </v-card>
        </v-dialog>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import SingleInputBox from "./SingleInputBox.vue";
import draggable from "vuedraggable";
import { ConfigType } from "@/data/ConfigData";

@Component({
    name: "input-box",
    components: {
        SingleInputBox,
        draggable
    },
})
export default class InputBox extends Vue {

    /**
     * Type of the param
     */
    @Prop({ type: String })
    public paramType!: ConfigType;

    /**
     * Value of the param
     */
    @Prop()
    public value!: any;

    /**
     * If true, the clear icon is displayed
     */
    @Prop({ type: Boolean, default: false})
    public clearable!: boolean;

    /**
     * If true, text boxes are displayed as filled
     */
    @Prop({ type: Boolean, default: false})
    public filled!: boolean;

    /**
     * Optional prepend icon
     */
    @Prop({default: null})
    public prependIcon!: string | null;

    /**
     * Optional label
     */
    @Prop({default: null})
    public label!: string | null;

    /**
     * Is the input value required
     */
    @Prop({ type: Boolean, default: false })
    public required!: boolean;

    /**
     * If true, invalid values (list with null entries and null entries) are also emitted
     */
    @Prop({ type: Boolean, default: false})
    public allowInvalid!: boolean;

    /**
     * If true, input is disabled
     */
    @Prop({ type: Boolean, default: false})
    public disabled!: boolean;

    /**
     * True if the paramType is a list type
     */
    private get isListType(): boolean {
        return this.paramType.startsWith("List[");
    }

    /**
     * List value converted to a string
     */
    private get listString(): string {
        return this.listValue.join(', ');
    }

    /**
     * Internal copied list value
     */
    private listValue: any[] = [];

    /**
     * True if list dialog is open
     */
    private listDialog = false;

    /**
     * Called on focus for list text field
     * Opens the dialog and removes focus from 
     * the list text field
     */
    private onListTextFieldFocus(): void {
        this.listDialog = true;
        (document.activeElement as HTMLElement | null)?.blur();
    }

    /**
     * Adds a list entry
     */
    private async addListEntry(index = this.listValue.length): Promise<void> {
        this.listValue.splice(index, 0, this.elementType == "str" ? "" : null);
        await this.$nextTick();
        (this.$refs.listInputBox as Vue[])[index].$el.querySelector("input")?.focus();
    }

    /**
     * Removes a list entry by index
     * 
     * @param index the index of the value that should be removed
     */
    private removeListEntry(index: number) {
        const newValue = [...this.listValue]
        newValue.splice(index, 1);
        this.listValue = newValue;
    }

    /**
     * Type of the element, if the type is a list type
     */
    private get elementType(): string {
        return this.paramType.replaceAll(/List\[|\]/g, "");
    }

    /**
     * Called on mount
     */
    mounted(): void {
        this.onValueChanged();
    }

    /**
     * Watcher for value
     * Updates listValue
     */
    @Watch("value", { deep: true })
    private onValueChanged(): void {
        if (Array.isArray(this.value)) {
            this.listValue = this.value;
        } else if (this.value) {
            this.listValue = [this.value];
        } else {
            this.listValue = [];
        }
    }

    /**
     * Watcher for listDialog
     * emits unput event on dialog close
     */
    @Watch("listDialog")
    private onListDialogChanged(): void {
        if (!this.listDialog) {
            if (this.allowInvalid) {
                this.$emit("input", this.listValue);
            } else {
                this.listValue = this.listValue.filter(item => item != undefined);
                this.$emit("input", this.listValue);
            }
        }
    }

    /**
     * Error for list text box
     * True if listValue contains undefined or null
     */
    private get listError(): boolean {
        return this.listValue.some(item => item == undefined);
    }
    
    /**
     * Called on input of the single input box
     * 
     * @param value the new value
     */
    private onSingleInput(value: any): void {
        this.$emit("input", (this.required && !this.allowInvalid) ? value ?? this.defaultValue : value);
    }

    /**
     * Default value for all types
     */
    private get defaultValue(): any {
        switch(this.paramType) {
            case ConfigType.STRING: {
                return "";
            }
            case ConfigType.INT:
            case ConfigType.FLOAT: {
                return 0;
            }
            case ConfigType.BOOL: {
                return true;
            }
            default: {
                return [];
            }
        }
    }

    /**
     * Imports python array from clipboard
     */
    private async importClipboard(): Promise<void> {
        try {
            let value = await navigator.clipboard.readText();
            value = value.replaceAll(/^\s*\[\s*|\s*\]\s*$/g, "");
            if (this.paramType != ConfigType.STRINGLIST) {
                const parts = value.split(/\s*,\s*/);
                switch (this.paramType) {
                    case ConfigType.INTLIST: {
                        this.listValue.push(...parts.map(item => Number.parseInt(item)));
                        break;
                    }
                    case ConfigType.FLOATLIST: {
                        this.listValue.push(...parts.map(item => Number.parseFloat(item)));
                        break;
                    }
                    case ConfigType.BOOLLIST: {
                        this.listValue.push(...parts.map(item => item == "True"));
                        break;
                    }
                    default: {
                        throw Error("ParamType not allowed")
                    }
                }
            } else {
                this.listValue.push(...this.parseStringList(value));
            }
        } catch (e) {
            console.error(e);
            this.$notifications.showError("Failed to parse clipboard content");
        }
    }

    /**
     * Parses a string list
     */
    private parseStringList(value: string): string[] {
        let inString = false;
        let escaped = false;
        let startChar = "'";
        const stringList = []
        let currentString = "";
        for (let i = 0; i < value.length; i++) {
            const char = value[i];
            if (inString) {
                if (escaped) {
                    if (char == "\\" || char == "'" || char == "\"") {
                        currentString += char;
                    }
                    escaped = false;
                } else {
                    if (char == startChar) {
                        stringList.push(currentString);
                        currentString = "";
                        inString = false;
                    } else if (char == "\\") {
                        escaped = true;
                    } else {
                        currentString += char;
                    }
                }
            } else {
                if (char == "'" || char == "\"") {
                    startChar = char;
                    inString = true;
                }
            }
        }
        return stringList;
    }

    /**
     *  On list enter keydown
     */
    private onListKeydown(index: number): void {
        this.addListEntry(index + 1);
    }
}
</script>
<style scoped>
.center-container {
    display: flex;
    justify-content: center;
}
.list-input-box {
    flex-grow: 1;
}
.draggable-element {
    display: flex;
    align-items: center;
}
.handle {
    cursor: grab;
}
.handle:active {
    cursor: grabbing;
}
.title-span {
    flex: 1 0 0px;
    overflow: hidden;
    white-space: nowrap;
    text-overflow: ellipsis;
}
</style>