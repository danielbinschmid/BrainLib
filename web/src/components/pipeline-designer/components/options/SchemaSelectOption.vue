<template>
    <v-combobox 
        dense 
        v-model="schema" 
        :items="schemas" 
        style="width:100%"
        class="no-underline"
    />
</template>

<script lang="ts">
import { NodeSchema } from '@/data/NodeSchema';
import { Component, InjectReactive, Prop, Vue, Watch } from 'vue-property-decorator';
import { getNodeSchema } from '../../util';

@Component({})
export default class SchemaSelectOption extends Vue {

    @Prop()
    node!: { onSchemaChanged: (schema: NodeSchema) => void };

    @Prop()
    option!: {
        schema?: string
    }

    @InjectReactive()
    schemas!: string[];

    private schema: string | null = null;

    @Watch("schema")
    async selectionChanged(): Promise<void> {
        if (this.schema != null) {
            this.node.onSchemaChanged(await getNodeSchema(this.schema!)!);
        }
    }

    @Watch("option", {deep: true}) 
    optionChanged(): void {
        this.schema = this.option.schema!;
    }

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