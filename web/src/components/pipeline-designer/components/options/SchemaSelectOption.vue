<template>
    <v-autocomplete 
        dense 
        v-model="schema" 
        :items="schemas" 
        style="width:100%"
        class="no-underline"
    />
</template>

<script lang="ts">
import { Component, InjectReactive, Prop, Vue, Watch } from 'vue-property-decorator';
import { getNodeSchema } from "@/api";
import * as api from "@/data/api";

/**
 * Option which allows selecting a NodeSchema from
 * an injected list of schemas
 */
@Component({})
export default class SchemaSelectOption extends Vue {

    /**
     * Node which uses this option, must have an 
     * onSchemaChanged function which is called when the
     * schema changes
     */
    @Prop()
    node!: { onSchemaChanged: (schema: api.NodeSchema) => void };

    /**
     * Options for this option, has the current schema id
     */
    @Prop()
    option!: {
        schema?: string
    }

    /**
     * Injected list of all schema ids
     */
    @InjectReactive()
    schemas!: string[];

    /**
     * The current selected schema id
     */
    private schema: string | null = null;

    /**
     * Watches schema and calls onSchemaChanged when the selcted schema
     * is not null
     */
    @Watch("schema")
    async selectionChanged(): Promise<void> {
        if (this.schema) {
            const nodeSchema = await getNodeSchema(this.schema!);
            if (nodeSchema != undefined) {
                this.node.onSchemaChanged(nodeSchema);
            }
        }
    }

    /**
     * Watches option deep and updates the selected schema
     * on change
     */
    @Watch("option", {deep: true}) 
    optionChanged(): void {
        this.schema = this.option.schema!;
    }

    /**
     * After create, the option has changed
     */
    created(): void {
        this.optionChanged();
    }
}
</script>
<style>
.no-underline .v-text-field__details {
    display: none;
}
.no-underline {
    margin-top: 0 !important;
}
</style>