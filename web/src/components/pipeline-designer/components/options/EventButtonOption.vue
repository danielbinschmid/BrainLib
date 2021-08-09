<template>
    <v-btn @click="button_clicked()"  
        style="width: 100%" 
        small
       
    >
        {{
            option.title
        }}
    </v-btn>
</template>

<script lang="ts">
import { Component, Prop, Vue } from 'vue-property-decorator';

@Component({})
export default class EventButtonOption extends Vue {

    @Prop()
    node!: { onButtonClicked: (input: string) => void };

    @Prop()
    option!: {
        title: string,
        case: string
    }

    button_clicked(): void {
        this.node.onButtonClicked(this.option.case);
    }
}
</script>